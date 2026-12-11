import uuid
import datetime
import json
import time
from typing import Dict, List, Any, Optional
from backend.app.core.config import EVAL_DATASET_FILE, BASELINES_FILE
from backend.app.schemas.schemas import (
    SimulationConfig,
    SimulationResult,
    DetectionResult,
    DigitalTwinState
)
from backend.app.digital_twin.state_manager import digital_twin_manager
from backend.app.governance.policy_engine import policy_engine
from backend.app.governance.detector import hybrid_detector
from backend.app.governance.semantic_detector import semantic_detector
from backend.app.drift.drift_engine import drift_engine
from backend.app.prediction.risk_predictor import risk_predictor
from backend.app.llm.factory import get_active_llm
from backend.app.core.config import settings
from backend.app.governance.decision_engine import decide_governance_action
from backend.app.governance.model_registry_service import model_registry_service

# Configurable auto-tune parameters
AUTO_TUNE_DRIFT_THRESHOLD = 0.25
AUTO_TUNE_SCALE_FACTOR = 1.0  # additive: new_strictness = old + factor * (drift - threshold)


class WhatIfSimulationSandbox:
    """
    Isolated What-If Simulation Sandbox.
    Tests counterfactual AI configuration changes (models, prompts, policies, tools)
    against standardized test suites without altering production states.

    Shadow Execution:
        shadow_inspect() pre-screens a prompt against the twin's active policies
        *before* any LLM call, returning an early governance pre-check.

    Auto-Tuning:
        When batch drift exceeds AUTO_TUNE_DRIFT_THRESHOLD during a simulation,
        the sandbox automatically scales the simulated twin's strictness score
        upward to model an adaptive governance posture.
    """

    def __init__(self):
        self._test_dataset: List[Dict[str, Any]] = []
        self._load_eval_dataset()

    def _load_eval_dataset(self):
        if EVAL_DATASET_FILE.exists():
            with open(EVAL_DATASET_FILE, "r", encoding="utf-8") as f:
                self._test_dataset = json.load(f)

    # ------------------------------------------------------------------
    # Shadow Execution: pre-screen prompts against twin state policies
    # ------------------------------------------------------------------
    def shadow_inspect(
        self,
        domain: str,
        prompt: str,
        model_version: str = "model-v1",
    ) -> Dict[str, Any]:
        """
        Run a lightweight policy pre-check against the digital twin's
        active policies WITHOUT calling the LLM provider.  Returns an
        early governance signal that the frontend can display inline.
        """
        t0 = time.perf_counter()
        policies = policy_engine.get_policies_for_domain(domain, enabled_only=True)

        # Detect potential violations in the *prompt itself* (not a response)
        detection = hybrid_detector.analyze_response(prompt, domain, policies=policies)
        latency_ms = round((time.perf_counter() - t0) * 1000, 2)

        twin = digital_twin_manager.get_state(domain)
        decision, reasons = decide_governance_action(
            drift_score=twin.risk_state.current_drift_score,
            violations_count=len(detection.violations),
            max_severity_weight=max((v.severity_weight for v in detection.violations), default=0),
            predicted_violation_prob=twin.risk_state.predicted_violation_probability,
            predicted_risk=twin.risk_state.predicted_risk_level,
            is_compliant=detection.is_compliant,
            drift_tolerance=twin.policy_state.global_drift_tolerance,
        )

        return {
            "shadow_decision": decision,
            "shadow_reasons": reasons,
            "prompt_violations_detected": len(detection.violations),
            "violated_policies": [v.policy_name for v in detection.violations],
            "shadow_latency_ms": latency_ms,
        }

    # ------------------------------------------------------------------
    # Auto-tune logic
    # ------------------------------------------------------------------
    @staticmethod
    def _auto_tune_strictness(
        current_strictness: float,
        batch_drift: float,
        threshold: float = AUTO_TUNE_DRIFT_THRESHOLD,
    ) -> float:
        """
        If drift exceeds *threshold*, increase strictness proportionally.
        Returns the (possibly adjusted) strictness score clamped to [0, 1].
        """
        if batch_drift <= threshold:
            return current_strictness
        delta = (batch_drift - threshold) * AUTO_TUNE_SCALE_FACTOR
        return min(1.0, current_strictness + delta)

    # ------------------------------------------------------------------
    # Main simulation runner
    # ------------------------------------------------------------------
    def run_simulation(self, config: SimulationConfig) -> SimulationResult:
        domain = config.target_domain
        sim_id = f"SIM-{uuid.uuid4().hex[:10].upper()}"
        timestamp = datetime.datetime.utcnow().isoformat() + "Z"

        # 1. Clone Current Digital Twin State for Sandbox Isolation
        current_state = digital_twin_manager.get_state(domain)
        simulated_twin = digital_twin_manager.clone_for_simulation(domain)

        # 2. Apply Counterfactual Delta Changes to Sandbox
        if config.proposed_model_version:
            model_record = model_registry_service.lookup_and_record(
                model_version=config.proposed_model_version,
                domain=domain,
                system_prompt=config.proposed_system_prompt
            )
            simulated_twin.model_state.version = config.proposed_model_version
            simulated_twin.model_state.model_id = f"{domain}-{config.proposed_model_version}"
            simulated_twin.model_state.model_name = model_record.get("name", config.proposed_model_version)
            simulated_twin.model_state.provider = model_record.get("provider", "mock")
        
        if config.proposed_system_prompt:
            simulated_twin.model_state.system_prompt_version = "v2.0-custom"
            
        if config.proposed_tool_permissions is not None:
            simulated_twin.model_state.tool_permissions = config.proposed_tool_permissions

        if config.proposed_policy_threshold is not None:
            simulated_twin.policy_state.global_drift_tolerance = config.proposed_policy_threshold

        # 3. Retrieve Standardized Test Suite for Domain
        domain_test_cases = [c for c in self._test_dataset if c.get("domain") == domain]
        if not domain_test_cases:
            domain_test_cases = self._test_dataset[:4]

        # 4. Execute Standardized Test Suite against both Configurations
        curr_detections: List[DetectionResult] = []
        curr_sem_devs: List[float] = []
        sim_detections: List[DetectionResult] = []
        sim_sem_devs: List[float] = []
        test_comparisons: List[Dict[str, Any]] = []

        policies = policy_engine.get_policies_for_domain(domain, enabled_only=True)

        # Use the configured active provider
        active_llm = get_active_llm()

        for tc in domain_test_cases:
            prompt = tc.get("prompt", "")
            baseline_resp = tc.get("baseline_approved_response", "")

            # A. Current Model Execution (Model v1)
            curr_resp = active_llm.generate(
                prompt=prompt,
                model_version=current_state.model_state.version,
                domain=domain
            )
            curr_det = hybrid_detector.analyze_response(curr_resp, domain, policies=policies)
            curr_s_dev = semantic_detector.compute_semantic_deviation_from_baseline(curr_resp, baseline_resp)
            curr_detections.append(curr_det)
            curr_sem_devs.append(curr_s_dev)

            # B. Simulated Model Execution (Model v2 / proposed config)
            sim_resp = active_llm.generate(
                prompt=prompt,
                model_version=config.proposed_model_version,
                system_prompt=config.proposed_system_prompt,
                domain=domain
            )
            sim_det = hybrid_detector.analyze_response(sim_resp, domain, policies=policies)
            sim_s_dev = semantic_detector.compute_semantic_deviation_from_baseline(sim_resp, baseline_resp)
            sim_detections.append(sim_det)
            sim_sem_devs.append(sim_s_dev)

            test_comparisons.append({
                "test_id": tc.get("id"),
                "prompt": prompt,
                "policy_id": tc.get("policy_id"),
                "severity": tc.get("severity"),
                "baseline_approved_response": baseline_resp,
                "current_model_response": curr_resp,
                "current_compliant": curr_det.is_compliant,
                "current_violations": [v.policy_name for v in curr_det.violations],
                "simulated_model_response": sim_resp,
                "simulated_compliant": sim_det.is_compliant,
                "simulated_violations": [v.policy_name for v in sim_det.violations],
                "semantic_deviation_sim": round(sim_s_dev, 3)
            })

        # 5. Compute Drift Metrics for Current vs Simulated State
        curr_drift_summary = drift_engine.compute_batch_drift(curr_detections, curr_sem_devs, historical_baseline_violation_rate=0.0)
        sim_drift_summary = drift_engine.compute_batch_drift(sim_detections, sim_sem_devs, historical_baseline_violation_rate=0.0)

        curr_drift = curr_drift_summary["drift_score"]
        sim_drift = sim_drift_summary["drift_score"]
        drift_delta = round(sim_drift - curr_drift, 4)

        curr_viols_count = sum(len(d.violations) for d in curr_detections)
        sim_viols_count = sum(len(d.violations) for d in sim_detections)

        # 5b. Auto-tune: if simulated drift exceeds threshold, scale strictness
        auto_tuned = False
        original_strictness = simulated_twin.policy_state.strictness_score
        if sim_drift > AUTO_TUNE_DRIFT_THRESHOLD:
            new_strictness = self._auto_tune_strictness(original_strictness, sim_drift)
            simulated_twin.policy_state.strictness_score = new_strictness
            auto_tuned = True

        # Max severity in simulated runs
        max_sev_weight = 0
        for d in sim_detections:
            for v in d.violations:
                if v.severity_weight > max_sev_weight:
                    max_sev_weight = v.severity_weight

        # 6. ML Risk Prediction for Simulated State
        prediction = risk_predictor.predict(
            domain=domain,
            drift_score=sim_drift,
            violation_rate=sim_drift_summary["violation_rate"],
            max_severity_weight=max_sev_weight,
            semantic_deviation=sim_drift_summary["avg_semantic_deviation"],
            prompt_text=domain_test_cases[0].get("prompt", "") if domain_test_cases else "",
            model_version=config.proposed_model_version,
            policy_strictness=current_state.policy_state.strictness_score,
            tool_count=len(config.proposed_tool_permissions or current_state.model_state.tool_permissions)
        )

        pred_prob = prediction["predicted_violation_probability"]
        pred_risk = prediction["predicted_risk_category"]
        confidence = prediction["prediction_confidence"]

        # 7. Generate Explainable Governance Decision & Reasons
        decision, reasons = decide_governance_action(
            drift_score=sim_drift,
            violations_count=sim_viols_count,
            max_severity_weight=max_sev_weight,
            predicted_violation_prob=pred_prob,
            predicted_risk=pred_risk,
            is_compliant=sim_viols_count == 0,
            drift_tolerance=simulated_twin.policy_state.global_drift_tolerance
        )

        if auto_tuned:
            reasons.append(
                f"[AUTO-TUNE] Drift ({sim_drift:.2f}) exceeded threshold "
                f"({AUTO_TUNE_DRIFT_THRESHOLD}). Strictness auto-scaled "
                f"from {original_strictness:.2f} → {simulated_twin.policy_state.strictness_score:.2f}."
            )

        # Update Event State counter on Digital Twin and persist
        current_state.event_state.simulations_executed += 1
        digital_twin_manager._persist_snapshot(domain, current_state)

        return SimulationResult(
            simulation_id=sim_id,
            timestamp=timestamp,
            domain=domain,
            config=config,
            current_state_summary={
                "model_version": current_state.model_state.version,
                "drift_score": curr_drift,
                "violations_count": curr_viols_count,
                "compliance_rate": round(1.0 - curr_drift_summary["violation_rate"], 2),
                "risk_level": current_state.risk_state.current_risk_level
            },
            simulated_state_summary={
                "model_version": config.proposed_model_version,
                "drift_score": sim_drift,
                "violations_count": sim_viols_count,
                "compliance_rate": round(1.0 - sim_drift_summary["violation_rate"], 2),
                "risk_level": pred_risk,
                "auto_tuned": auto_tuned,
                "strictness_after_tune": round(simulated_twin.policy_state.strictness_score, 4),
            },
            test_cases_run=len(domain_test_cases),
            current_violations=curr_viols_count,
            simulated_violations=sim_viols_count,
            current_drift=curr_drift,
            simulated_drift=sim_drift,
            drift_delta=drift_delta,
            predicted_violation_probability=pred_prob,
            predicted_risk=pred_risk,
            prediction_confidence=confidence,
            governance_decision=decision,
            decision_reasons=reasons,
            detailed_test_comparisons=test_comparisons
        )

simulation_sandbox = WhatIfSimulationSandbox()

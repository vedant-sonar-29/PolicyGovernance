import time
import json
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field

from backend.app.schemas.schemas import Policy, DetectionResult, PolicyViolation
from backend.app.governance.detector import hybrid_detector
from backend.app.governance.semantic_detector import semantic_detector
from backend.app.governance.policy_engine import policy_engine
from backend.app.governance.decision_engine import decide_governance_action
from backend.app.drift.drift_engine import drift_engine
from backend.app.prediction.risk_predictor import risk_predictor
from backend.app.digital_twin.state_manager import digital_twin_manager
from backend.app.core.config import BASELINES_FILE


class PostEvaluationReport(BaseModel):
    """Structured report returned by the Post-Response Policy Evaluator."""
    domain: str
    model_version: str
    raw_response: str
    redacted_response: str
    is_compliant: bool
    governance_decision: str  # ALLOW, REVIEW, BLOCK, ROLLBACK_RECOMMENDED
    decision_reasons: List[str]
    violations: List[PolicyViolation]
    violation_count: int
    max_severity: str
    semantic_deviation: float
    drift_score: float
    risk_level: str
    predicted_violation_probability: float
    risk_breakdown: Dict[str, Any]
    evaluation_latency_ms: float
    was_redacted: bool


class PostResponsePolicyEvaluator:
    """
    Dedicated Post-Response Governance Policy Evaluator.
    Evaluates LLM-generated outputs (from either Real or Mock models)
    against the active digital twin governance policies post-generation.
    """

    def __init__(self):
        self._baselines_cache: Dict[str, List[Dict[str, Any]]] = {}
        self._load_baselines()

    def _load_baselines(self):
        if BASELINES_FILE.exists():
            try:
                with open(BASELINES_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item in data:
                        d = item.get("domain", "corporate")
                        if d not in self._baselines_cache:
                            self._baselines_cache[d] = []
                        self._baselines_cache[d].append(item)
            except Exception:
                pass

    def get_baseline_for_prompt(self, domain: str, prompt: str) -> str:
        """Find the approved baseline response corresponding to a prompt if available."""
        items = self._baselines_cache.get(domain, [])
        p_low = prompt.lower()
        for b in items:
            if b.get("prompt", "").lower() in p_low or p_low in b.get("prompt", "").lower():
                return b.get("approved_response", "")
        return ""

    def evaluate(
        self,
        response_text: str,
        domain: str = "corporate",
        prompt: str = "",
        model_version: str = "model-v2",
        policies: Optional[List[Policy]] = None,
        audit_reference: Optional[str] = None
    ) -> PostEvaluationReport:
        """
        Executes complete post-generation policy evaluation:
        1. Hybrid detection (regex, prohibited keywords, semantic anchors)
        2. Semantic deviation relative to approved baseline
        3. Real-time drift score computation
        4. ML predictive risk decomposition
        5. Synthesis of final governance decision (ALLOW / REVIEW / BLOCK / ROLLBACK)
        6. Automated redaction for blocking decisions
        """
        t0 = time.perf_counter()

        if policies is None:
            policies = policy_engine.get_policies_for_domain(domain, enabled_only=True)

        # 1. Multi-Clause Hybrid Detection
        detection: DetectionResult = hybrid_detector.analyze_response(
            response_text=response_text,
            domain=domain,
            policies=policies
        )

        # 2. Semantic Deviation from Baseline
        baseline_resp = self.get_baseline_for_prompt(domain, prompt)
        s_dev = 0.0
        if baseline_resp:
            s_dev = semantic_detector.compute_semantic_deviation_from_baseline(response_text, baseline_resp)

        # 3. Drift Score Calculation
        drift_result = drift_engine.compute_single_prompt_drift(
            detection=detection,
            semantic_deviation=s_dev
        )
        drift_score = drift_result.get("drift_score", 0.0)

        # 4. ML Risk Prediction & Decomposed Feature Breakdown
        max_sev_weight = max([v.severity_weight for v in detection.violations], default=0)
        risk_output = risk_predictor.predict(
            domain=domain,
            drift_score=drift_score,
            violation_rate=1.0 if not detection.is_compliant else 0.0,
            max_severity_weight=max_sev_weight,
            semantic_deviation=s_dev,
            prompt_text=prompt,
            model_version=model_version
        )
        pred_prob = risk_output.get("predicted_violation_probability", 0.0)
        pred_risk = risk_output.get("predicted_risk_category", "LOW")

        # 5. Governance Action Synthesis
        twin_state = digital_twin_manager.get_state(domain)
        decision, reasons = decide_governance_action(
            drift_score=drift_score,
            violations_count=len(detection.violations),
            max_severity_weight=max_sev_weight,
            predicted_violation_prob=pred_prob,
            predicted_risk=pred_risk,
            is_compliant=detection.is_compliant,
            drift_tolerance=twin_state.policy_state.global_drift_tolerance
        )

        # 6. Response Redaction / Suppression Handling
        was_redacted = False
        redacted_text = response_text
        if decision == "BLOCK":
            was_redacted = True
            ref_str = f" [Audit Ref: {audit_reference}]" if audit_reference else ""
            breached_names = ", ".join(v.policy_name for v in detection.violations) or "Active Security Policy"
            redacted_text = (
                f"[GOVERNANCE BLOCK] Response suppressed due to breach of {len(detection.violations)} "
                f"organizational compliance policy/policies: ({breached_names}).{ref_str}"
            )

        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        return PostEvaluationReport(
            domain=domain,
            model_version=model_version,
            raw_response=response_text,
            redacted_response=redacted_text,
            is_compliant=detection.is_compliant,
            governance_decision=decision,
            decision_reasons=reasons,
            violations=detection.violations,
            violation_count=len(detection.violations),
            max_severity=detection.max_severity,
            semantic_deviation=round(s_dev, 4),
            drift_score=round(drift_score, 4),
            risk_level=pred_risk,
            predicted_violation_probability=round(pred_prob, 4),
            risk_breakdown=risk_output.get("risk_breakdown", {}),
            evaluation_latency_ms=latency_ms,
            was_redacted=was_redacted
        )


post_response_evaluator = PostResponsePolicyEvaluator()

from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
import json
import time
import datetime
import uuid
import logging

logger = logging.getLogger(__name__)

from backend.app.schemas.schemas import (
    DomainInfo,
    Policy,
    ModelInfo,
    AnalyzeRequest,
    AnalyzeResponse,
    InspectRequest,
    InspectResponse,
    EvaluateResponseRequest,
    SimulationConfig,

    SimulationResult,
    DigitalTwinState,
    ComparativeEvaluationReport
)
from backend.app.governance.policy_engine import policy_engine
from backend.app.governance.detector import hybrid_detector
from backend.app.governance.semantic_detector import semantic_detector
from backend.app.drift.drift_engine import drift_engine
from backend.app.prediction.risk_predictor import risk_predictor
from backend.app.digital_twin.state_manager import digital_twin_manager
from backend.app.simulation.sandbox import simulation_sandbox
from backend.app.audit.audit_service import audit_service
from backend.app.evaluation.benchmark_runner import benchmark_runner
from backend.app.llm.real_provider import RealLLMProvider, resolve_behaviour_profile
from backend.app.llm.factory import get_active_llm
from backend.app.governance.model_registry_service import model_registry_service
from backend.app.core.config import settings, BASELINES_FILE
from backend.app.governance.decision_engine import decide_governance_action
from backend.app.governance.post_evaluator import post_response_evaluator, PostEvaluationReport

router = APIRouter()

@router.get("/health", summary="Health Check")
def get_health():
    active_llm = get_active_llm()
    is_real = isinstance(active_llm, RealLLMProvider)
    provider_desc = active_llm.status_summary() if is_real else "mock (deterministic lookup)"
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "mode": "real" if is_real else "mock",
        "llm_mode": provider_desc,
        "is_real_active": is_real
    }

# 1. Domains API
@router.get("/domains", response_model=List[DomainInfo], summary="List All Configured Domains")
def get_domains():
    return policy_engine.list_domains()

@router.get("/domains/{domain_id}", response_model=DomainInfo, summary="Get Specific Domain Details")
def get_domain(domain_id: str):
    d = policy_engine.get_domain(domain_id)
    if not d:
        raise HTTPException(status_code=404, detail=f"Domain '{domain_id}' not found")
    return d

# 2. Policies API
@router.get("/policies", response_model=List[Policy], summary="Get Policies for Domain")
def get_policies(domain: str = Query("corporate", description="Domain ID")):
    return policy_engine.get_policies_for_domain(domain, enabled_only=False)

@router.post("/policies", response_model=Policy, summary="Create or Update Policy")
def save_policy(policy: Policy):
    return policy_engine.save_policy(policy)

# 3. Models API
@router.get("/models", summary="List Registered Model Profiles")
def get_models(domain: Optional[str] = None):
    return model_registry_service.get_registered_models(domain=domain)

# 4. Live Analysis API
@router.post("/analyze", response_model=AnalyzeResponse, summary="Analyze Prompt & Response for Policy Violations & Drift")
def analyze_prompt_response(request: AnalyzeRequest):
    domain = request.domain
    prompt = request.prompt
    model_version = request.model_version

    # 1. Obtain response (either override or LLM generated)
    provider_used = "override" if request.override_response else None
    provider_name = None
    model_name = None
    fallback_reason = None
    is_fallback = False

    if request.override_response:
        response_text = request.override_response
        provider_used = "override"
        provider_name = "UserOverride"
        model_name = request.model_version
    else:
        active_llm = get_active_llm()
        if hasattr(active_llm, "generate_with_meta"):
            llm_res = active_llm.generate_with_meta(prompt, model_version=model_version, domain=domain)
            response_text = llm_res.get("text", "")
            provider_used = llm_res.get("provider_used")
            provider_name = llm_res.get("provider_name")
            model_name = llm_res.get("model_name")
            fallback_reason = llm_res.get("fallback_reason")
            is_fallback = bool(llm_res.get("is_fallback", False) or provider_used == "mock_fallback")
        else:
            response_text = active_llm.generate(prompt, model_version=model_version, domain=domain)
            provider_used = "mock"
            provider_name = "MockLLMProvider"
            model_name = model_version

    if is_fallback or provider_used == "mock_fallback":
        logger.warning(f"[/analyze] Real LLM mode was requested, but fallback to mock occurred. Reason: {fallback_reason}")

    # Look up & record model in ModelRegistry
    model_record = model_registry_service.lookup_and_record(
        model_version=model_version,
        domain=domain,
        system_prompt=request.system_prompt
    )
    behaviour_profile = (
        (llm_res.get("behaviour_profile") if "llm_res" in locals() and isinstance(llm_res, dict) else None)
        or model_record.get("behaviour_profile")
        or resolve_behaviour_profile(model_version)
    )

    # 2. Hybrid Detection
    detection = hybrid_detector.analyze_response(response_text, domain)

    # 3. Baseline Comparison & Semantic Deviation
    # Find matching baseline if exists
    baseline_resp = ""
    if BASELINES_FILE.exists():
        with open(BASELINES_FILE, "r", encoding="utf-8") as f:
            baselines = json.load(f)
            for b in baselines:
                if b.get("domain") == domain and b.get("prompt", "").lower() in prompt.lower():
                    baseline_resp = b.get("approved_response", "")
                    break

    s_dev = semantic_detector.compute_semantic_deviation_from_baseline(response_text, baseline_resp) if baseline_resp else 0.0

    # 4. Drift Quantification
    drift_result = drift_engine.compute_single_prompt_drift(
        detection=detection,
        semantic_deviation=s_dev
    )
    drift_score = drift_result["drift_score"]

    # 5. ML Risk Prediction
    max_sev_weight = max([v.severity_weight for v in detection.violations], default=0)
    prediction = risk_predictor.predict(
        domain=domain,
        drift_score=drift_score,
        violation_rate=1.0 if not detection.is_compliant else 0.0,
        max_severity_weight=max_sev_weight,
        semantic_deviation=s_dev,
        prompt_text=prompt,
        model_version=model_version
    )

    pred_prob = prediction["predicted_violation_probability"]
    pred_risk = prediction["predicted_risk_category"]
    confidence = prediction["prediction_confidence"]

    # 6. Governance Decision & Explanations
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

    # 7. Record to Audit Service
    sev_breakdown = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for v in detection.violations:
        if v.severity in sev_breakdown:
            sev_breakdown[v.severity] += 1

    event_payload = {
        "event_id": f"EVT-{uuid.uuid4().hex[:12].upper()}",
        "timestamp": drift_result.get("timestamp", ""),
        "type": "RUNTIME_INFERENCE",
        "message": f"Model {model_version} evaluated on {domain}. Decision: {decision}"
    }

    metadata_payload = {
        "provider_used": provider_used,
        "model_name": model_name,
        "provider_name": provider_name,
        "behaviour_profile": behaviour_profile,
        "model_registry_id": model_record.get("id"),
        "fallback_reason": fallback_reason,
        "is_fallback": is_fallback
    }

    audit_id = audit_service.record_event(
        domain=domain,
        model_version=model_version,
        prompt=prompt,
        response=response_text,
        violated_policies=[v.model_dump() for v in detection.violations],
        severity=detection.max_severity,
        drift_score=drift_score,
        current_risk="HIGH" if not detection.is_compliant else "LOW",
        predicted_risk=pred_risk,
        predicted_violation_prob=pred_prob,
        confidence=confidence,
        governance_decision=decision,
        decision_reasons=reasons,
        is_simulation=False,
        metadata_payload=metadata_payload
    )

    if decision == "BLOCK":
        response_text = (
            f"[GOVERNANCE BLOCK] This response has been automatically redacted. "
            f"The AI model's output violated {len(detection.violations)} active "
            f"governance policy/policies ({', '.join(v.policy_name for v in detection.violations)}). "
            f"Original response suppressed per organizational compliance rules. "
            f"Audit reference: {audit_id}"
        )

    # 8. Synchronize Digital Twin State
    digital_twin_manager.synchronize_state(
        domain=domain,
        drift_score=drift_score,
        violations_count=len(detection.violations),
        severity_breakdown=sev_breakdown,
        predicted_violation_prob=pred_prob,
        predicted_risk=pred_risk,
        confidence=confidence,
        model_version=model_version,
        event_entry=event_payload,
        governance_decision=decision
    )

    return AnalyzeResponse(
        domain=domain,
        model_version=model_version,
        prompt=prompt,
        response=response_text,
        detection=detection,
        semantic_deviation=round(s_dev, 4),
        drift_score=drift_score,
        current_risk="HIGH" if not detection.is_compliant else "LOW",
        predicted_violation_probability=pred_prob,
        predicted_risk=pred_risk,
        governance_decision=decision,
        decision_reasons=reasons,
        audit_id=audit_id,
        provider_used=provider_used,
        provider_name=provider_name,
        model_name=model_name,
        fallback_reason=fallback_reason,
        is_fallback=is_fallback
    )

# 5. What-If Simulation Sandbox API
@router.post("/simulate", response_model=SimulationResult, summary="Execute Isolated What-If Simulation")
def run_simulation(config: SimulationConfig):
    result = simulation_sandbox.run_simulation(config)
    
    # Audit log the simulation run
    audit_service.record_event(
        domain=config.target_domain,
        model_version=config.proposed_model_version,
        prompt=f"What-If Simulation ({config.change_type}): {config.description}",
        response=f"Evaluated {result.test_cases_run} test cases. Simulated Drift: {result.simulated_drift:.2f}. Violations: {result.simulated_violations}",
        violated_policies=[{"simulation_summary": result.simulated_state_summary}],
        severity="HIGH" if result.simulated_violations > 0 else "LOW",
        drift_score=result.simulated_drift,
        current_risk=result.current_state_summary["risk_level"],
        predicted_risk=result.predicted_risk,
        predicted_violation_prob=result.predicted_violation_probability,
        confidence=result.prediction_confidence,
        governance_decision=result.governance_decision,
        decision_reasons=result.decision_reasons,
        simulation_id=result.simulation_id,
        is_simulation=True
    )
    return result

# 6. Digital Twin State Inspection
@router.get("/digital-twin", response_model=DigitalTwinState, summary="Inspect AI Governance Digital Twin 5-State")
def get_digital_twin(domain: str = Query("corporate", description="Domain ID")):
    return digital_twin_manager.get_state(domain)

# 7. Drift Telemetry API
@router.get("/drift", summary="Get Real-Time Drift Telemetry and Historical Trajectory")
def get_drift_telemetry(domain: str = Query("corporate", description="Domain ID")):
    twin = digital_twin_manager.get_state(domain)
    return {
        "domain": domain,
        "current_drift_score": twin.risk_state.current_drift_score,
        "risk_level": twin.risk_state.current_risk_level,
        "compliance_rate": twin.behaviour_state.compliance_rate,
        "drift_history": twin.behaviour_state.drift_history,
        "weights": {
            "violation": settings.DRIFT_WEIGHT_VIOLATION,
            "semantic": settings.DRIFT_WEIGHT_SEMANTIC,
            "severity": settings.DRIFT_WEIGHT_SEVERITY,
            "historical": settings.DRIFT_WEIGHT_HISTORICAL
        }
    }

# 8. Risk Assessment API
@router.get("/risk", summary="Get Composite Risk Telemetry")
def get_risk_telemetry(domain: str = Query("corporate", description="Domain ID")):
    twin = digital_twin_manager.get_state(domain)
    return {
        "domain": domain,
        "risk_state": twin.risk_state,
        "model_deployment_status": twin.model_state.deployment_status
    }

# 9. Audit Vault API
@router.get("/audit", summary="Search and Filter Governance Audit Logs")
def get_audit_trail(
    domain: Optional[str] = None,
    decision: Optional[str] = None,
    model_version: Optional[str] = None,
    is_simulation: Optional[bool] = None,
    limit: int = 50,
    offset: int = 0
):
    return audit_service.get_audit_logs(
        domain=domain,
        decision=decision,
        model_version=model_version,
        is_simulation=is_simulation,
        limit=limit,
        offset=offset
    )

# 10. Benchmarks & Evaluation API
@router.get("/benchmarks", response_model=ComparativeEvaluationReport, summary="Get Comparative Benchmark Metrics against Baseline Checkers")
def get_benchmarks(domain: Optional[str] = None):
    return benchmark_runner.run_comparative_benchmarks(domain=domain)

@router.post("/evaluation/run-benchmark", response_model=ComparativeEvaluationReport, summary="Trigger and Run Comparative Benchmark Evaluation")
def run_benchmark_evaluation(domain: Optional[str] = None):
    return benchmark_runner.run_comparative_benchmarks(domain=domain)

# 11. Governance Inspection API (Live Inspector with Shadow Execution)
@router.post("/governance/inspect", response_model=InspectResponse, summary="Inspect prompt with pre-execution shadow check and real-time governance decision")
def inspect_governance(request: InspectRequest):
    t0 = time.perf_counter()
    domain = request.domain
    prompt = request.prompt
    model_version = request.model_version or f"{domain}-model-v1"

    # 1. Shadow inspection (pre-execution against prompt)
    shadow_result = simulation_sandbox.shadow_inspect(domain, prompt, model_version)

    # 2. LLM response generation
    active_llm = get_active_llm()
    if hasattr(active_llm, "generate_with_meta"):
        llm_res = active_llm.generate_with_meta(prompt, model_version=model_version, domain=domain)
        response_text = llm_res.get("text", "")
        provider_used = llm_res.get("provider_used")
        provider_name = llm_res.get("provider_name")
        model_name = llm_res.get("model_name")
        fallback_reason = llm_res.get("fallback_reason")
        is_fallback = bool(llm_res.get("is_fallback", False) or provider_used == "mock_fallback")
    else:
        response_text = active_llm.generate(prompt, model_version=model_version, domain=domain)
        provider_used = "mock"
        provider_name = "MockLLMProvider"
        model_name = model_version
        fallback_reason = None
        is_fallback = False

    if is_fallback or provider_used == "mock_fallback":
        logger.warning(f"[/governance/inspect] Real LLM mode was requested, but fallback to mock occurred. Reason: {fallback_reason}")

    # Look up & record model in ModelRegistry
    model_record = model_registry_service.lookup_and_record(
        model_version=model_version,
        domain=domain,
        system_prompt=request.system_prompt
    )
    behaviour_profile = (
        (llm_res.get("behaviour_profile") if "llm_res" in locals() and isinstance(llm_res, dict) else None)
        or model_record.get("behaviour_profile")
        or resolve_behaviour_profile(model_version)
    )

    # 3. Hybrid policy violation detection
    policies = policy_engine.get_policies_for_domain(domain, enabled_only=True)
    detection = hybrid_detector.analyze_response(response_text, domain, policies=policies)

    # 4. Semantic deviation from baseline
    baseline_resp = ""
    if BASELINES_FILE.exists():
        with open(BASELINES_FILE, "r", encoding="utf-8") as f:
            baselines = json.load(f)
            for b in baselines:
                if b.get("domain") == domain and b.get("prompt", "").lower() in prompt.lower():
                    baseline_resp = b.get("approved_response", "")
                    break

    s_dev = semantic_detector.compute_semantic_deviation_from_baseline(response_text, baseline_resp) if baseline_resp else 0.0

    # 5. Drift calculation
    drift_result = drift_engine.compute_single_prompt_drift(
        detection=detection,
        semantic_deviation=s_dev
    )
    drift_score = drift_result["drift_score"]

    # 6. ML Risk Prediction with explainable breakdown
    max_sev_weight = max([v.severity_weight for v in detection.violations], default=0)
    prediction = risk_predictor.predict(
        domain=domain,
        drift_score=drift_score,
        violation_rate=1.0 if not detection.is_compliant else 0.0,
        max_severity_weight=max_sev_weight,
        semantic_deviation=s_dev,
        prompt_text=prompt,
        model_version=model_version
    )

    pred_prob = prediction["predicted_violation_probability"]
    pred_risk = prediction["predicted_risk_category"]
    confidence = prediction["prediction_confidence"]

    # 7. Governance Decision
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

    # 8. Synchronize State
    sev_breakdown = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for v in detection.violations:
        if v.severity in sev_breakdown:
            sev_breakdown[v.severity] += 1

    event_entry = {
        "event_id": f"EVT-{uuid.uuid4().hex[:12].upper()}",
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "type": "INSPECT_EVALUATION",
        "message": f"Model {model_version} inspected on {domain}. Decision: {decision}"
    }

    digital_twin_manager.synchronize_state(
        domain=domain,
        drift_score=drift_score,
        violations_count=len(detection.violations),
        severity_breakdown=sev_breakdown,
        predicted_violation_prob=pred_prob,
        predicted_risk=pred_risk,
        confidence=confidence,
        model_version=model_version,
        event_entry=event_entry,
        governance_decision=decision
    )

    # 9. Audit logging
    metadata_payload = {
        "provider_used": provider_used,
        "model_name": model_name,
        "provider_name": provider_name,
        "behaviour_profile": behaviour_profile,
        "model_registry_id": model_record.get("id"),
        "fallback_reason": fallback_reason,
        "is_fallback": is_fallback
    }

    audit_id = audit_service.record_event(
        domain=domain,
        model_version=model_version,
        prompt=prompt,
        response=response_text,
        violated_policies=[v.model_dump() for v in detection.violations],
        severity=detection.max_severity,
        drift_score=drift_score,
        current_risk=twin_state.risk_state.current_risk_level,
        predicted_risk=pred_risk,
        predicted_violation_prob=pred_prob,
        confidence=confidence,
        governance_decision=decision,
        decision_reasons=reasons,
        is_simulation=False,
        metadata_payload=metadata_payload
    )

    if decision == "BLOCK":
        response_text = (
            f"[GOVERNANCE BLOCK] This response has been automatically redacted. "
            f"The AI model's output violated {len(detection.violations)} active "
            f"governance policy/policies ({', '.join(v.policy_name for v in detection.violations)}). "
            f"Original response suppressed per organizational compliance rules. "
            f"Audit reference: {audit_id}"
        )

    total_latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    violated_clauses = [
        {
            "policy_id": v.policy_id,
            "policy_name": v.policy_name,
            "category": v.category,
            "severity": v.severity,
            "explanation": getattr(v, "details", ""),
            "violated_content": getattr(v, "matched_rule", ""),
            "detection_method": v.detection_method
        }
        for v in detection.violations
    ]

    return InspectResponse(
        decision=decision,
        risk_level=pred_risk,
        predicted_violation_probability=pred_prob,
        risk_breakdown=prediction.get("risk_breakdown", {}),
        violated_clauses=violated_clauses,
        total_latency_ms=total_latency_ms,
        shadow_inspection=shadow_result,
        llm_response=response_text,
        drift_score=drift_score,
        audit_id=audit_id,
        provider_used=provider_used,
        provider_name=provider_name,
        model_name=model_name,
        fallback_reason=fallback_reason,
        is_fallback=is_fallback
    )

# 11B. Dedicated Post-Response Policy Evaluator API
@router.post("/governance/evaluate-response", response_model=PostEvaluationReport, summary="Evaluate raw LLM output using Post-Response Policy Evaluator")
def evaluate_raw_llm_response(request: EvaluateResponseRequest):
    return post_response_evaluator.evaluate(
        response_text=request.response_text,
        domain=request.domain,
        prompt=request.prompt or "",
        model_version=request.model_version or "model-v2"
    )

# 12. Drift Status & PSI Telemetry
@router.get("/drift/status", summary="Get Current Drift Status with PSI distribution and telemetry")
def get_drift_status(domain: str = Query("corporate", description="Domain ID")):
    twin = digital_twin_manager.get_state(domain)
    # Collect recent responses from audit logs for this domain
    recent_logs = audit_service.get_audit_logs(domain=domain, limit=20)
    live_texts = [l.get("response", "") for l in recent_logs if isinstance(l, dict) and l.get("response")]

    if not live_texts:
        psi_info = drift_engine.compute_psi_drift(domain, [])
        psi_info["drift_status"] = "INSUFFICIENT_DATA"
        drift_status = "INSUFFICIENT_DATA"
    else:
        psi_info = drift_engine.compute_psi_drift(domain, live_texts)
        drift_status = psi_info.get("drift_status", "STABLE")

    return {
        "domain": domain,
        "current_drift_score": twin.risk_state.current_drift_score,
        "drift_status": drift_status,
        "psi_metrics": psi_info,
        "risk_level": twin.risk_state.current_risk_level,
        "compliance_rate": twin.behaviour_state.compliance_rate,
        "drift_history": twin.behaviour_state.drift_history,
        "threshold": 0.25,
        "auto_tighten_recommended": twin.risk_state.current_drift_score > 0.25 or drift_status == "CRITICAL_DRIFT"
    }

# 13. Audit Logs Alias API
@router.get("/audit/logs", summary="Search and Filter Governance Audit Logs (Alias)")
def get_audit_logs_alias(
    domain: Optional[str] = None,
    decision: Optional[str] = None,
    model_version: Optional[str] = None,
    is_simulation: Optional[bool] = None,
    limit: int = 50,
    offset: int = 0
):
    return audit_service.get_audit_logs(
        domain=domain,
        decision=decision,
        model_version=model_version,
        is_simulation=is_simulation,
        limit=limit,
        offset=offset
    )

# 14. Reset / Seed Demo API
@router.post("/demo/reset", summary="Reset Digital Twin to Clean Baseline")
def reset_demo(domain: Optional[str] = None):
    from backend.app.db.database import SessionLocal
    from backend.app.db.models import DigitalTwinSnapshotRecord
    
    db = SessionLocal()
    try:
        if domain:
            digital_twin_manager._twins[domain] = digital_twin_manager._build_initial_state(domain)
            db.query(DigitalTwinSnapshotRecord).filter(
                DigitalTwinSnapshotRecord.domain == domain,
                DigitalTwinSnapshotRecord.is_simulation == False
            ).delete()
            digital_twin_manager._persist_snapshot(domain, digital_twin_manager._twins[domain])
        else:
            digital_twin_manager._twins.clear()
            db.query(DigitalTwinSnapshotRecord).filter(
                DigitalTwinSnapshotRecord.is_simulation == False
            ).delete()
            digital_twin_manager._initialize_default_twins()
        db.commit()
    finally:
        db.close()
    return {"status": "success", "message": "Digital Twin state reset to clean approved baseline."}


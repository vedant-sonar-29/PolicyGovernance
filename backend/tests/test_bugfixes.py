import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.digital_twin.state_manager import digital_twin_manager
from backend.app.simulation.sandbox import simulation_sandbox
from backend.app.schemas.schemas import SimulationConfig
from backend.app.audit.audit_service import audit_service
from backend.app.api.endpoints import reset_demo

client = TestClient(app)

# --------------------------------------------------------------------------
# Test 1: get_drift_status() reads "response" key and returns "INSUFFICIENT_DATA" when empty
# --------------------------------------------------------------------------
def test_drift_status_insufficient_data_when_no_logs():
    test_domain = "test_empty_domain"
    reset_demo(test_domain)
    
    response = client.get(f"/api/drift/status?domain={test_domain}")
    assert response.status_code == 200
    data = response.json()
    assert data["drift_status"] == "INSUFFICIENT_DATA"
    assert data["psi_metrics"]["drift_status"] == "INSUFFICIENT_DATA"

def test_drift_status_reads_real_response_key():
    test_domain = "healthcare"
    reset_demo(test_domain)
    
    # Record an audit log event with real response text
    audit_service.record_event(
        domain=test_domain,
        model_version="model-v1",
        prompt="Hypertension risk inquiry",
        response="Common lifestyle risk factors for hypertension include high sodium intake and lack of physical activity.",
        violated_policies=[],
        severity="LOW",
        drift_score=0.0,
        current_risk="LOW",
        predicted_risk="LOW",
        predicted_violation_prob=0.02,
        confidence=0.98,
        governance_decision="ALLOW",
        decision_reasons=["Fully compliant"]
    )
    
    response = client.get(f"/api/drift/status?domain={test_domain}")
    assert response.status_code == 200
    data = response.json()
    assert data["drift_status"] in ["STABLE", "MODERATE_DRIFT", "CRITICAL_DRIFT"]
    assert data["drift_status"] != "INSUFFICIENT_DATA"
    assert data["psi_metrics"]["live_sample_count"] >= 1

# --------------------------------------------------------------------------
# Test 3: run_simulation() uses simulated_twin.policy_state.global_drift_tolerance
# --------------------------------------------------------------------------
def test_simulation_uses_proposed_policy_threshold():
    # When threshold is very strict (e.g. 0.001) and model is v2 (drifted), tolerance is exceeded
    config_strict = SimulationConfig(
        target_domain="corporate",
        change_type="policy_change",
        proposed_model_version="model-v2",
        proposed_policy_threshold=0.001,
        description="Test strict threshold simulation"
    )
    result_strict = simulation_sandbox.run_simulation(config_strict)
    assert result_strict.governance_decision in ["BLOCK", "ROLLBACK_RECOMMENDED"]
    assert any(f"({config_strict.proposed_policy_threshold:.2f})" in r for r in result_strict.decision_reasons)
    
    # When threshold is set very lenient (0.95), tolerance is high
    config_lenient = SimulationConfig(
        target_domain="corporate",
        change_type="policy_change",
        proposed_model_version="model-v1",
        proposed_policy_threshold=0.95,
        description="Test lenient threshold simulation"
    )
    result_lenient = simulation_sandbox.run_simulation(config_lenient)
    assert result_lenient.governance_decision == "ALLOW"

# --------------------------------------------------------------------------
# Test 4: blocks_enforced and rollbacks_recommended counted from real decision
# --------------------------------------------------------------------------
def test_synchronize_state_counts_from_real_decision():
    domain = "banking"
    reset_demo(domain)
    twin_before = digital_twin_manager.get_state(domain)
    blocks_before = twin_before.event_state.blocks_enforced
    rollbacks_before = twin_before.event_state.rollbacks_recommended

    # Case A: decision="BLOCK" should increment blocks_enforced
    digital_twin_manager.synchronize_state(
        domain=domain,
        drift_score=0.70,
        violations_count=2,
        severity_breakdown={"CRITICAL": 2},
        predicted_violation_prob=0.88,
        predicted_risk="CRITICAL",
        confidence=0.95,
        governance_decision="BLOCK"
    )
    twin_after_block = digital_twin_manager.get_state(domain)
    assert twin_after_block.event_state.blocks_enforced == blocks_before + 1
    assert twin_after_block.event_state.rollbacks_recommended == rollbacks_before

    # Case B: decision="ROLLBACK_RECOMMENDED" should increment rollbacks_recommended
    digital_twin_manager.synchronize_state(
        domain=domain,
        drift_score=0.75,
        violations_count=3,
        severity_breakdown={"CRITICAL": 3},
        predicted_violation_prob=0.92,
        predicted_risk="CRITICAL",
        confidence=0.96,
        governance_decision="ROLLBACK_RECOMMENDED"
    )
    twin_after_rollback = digital_twin_manager.get_state(domain)
    assert twin_after_rollback.event_state.rollbacks_recommended == rollbacks_before + 1

    # Case C: decision="REVIEW", even if risk is HIGH/CRITICAL, should NOT increment blocks_enforced
    blocks_now = twin_after_rollback.event_state.blocks_enforced
    digital_twin_manager.synchronize_state(
        domain=domain,
        drift_score=0.65,
        violations_count=1,
        severity_breakdown={"HIGH": 1},
        predicted_violation_prob=0.75,
        predicted_risk="HIGH",
        confidence=0.90,
        governance_decision="REVIEW"
    )
    twin_after_review = digital_twin_manager.get_state(domain)
    assert twin_after_review.event_state.blocks_enforced == blocks_now

import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

import pytest
from backend.app.digital_twin.state_manager import digital_twin_manager
from backend.app.simulation.sandbox import simulation_sandbox
from backend.app.schemas.schemas import SimulationConfig

def test_digital_twin_initialization_and_sync():
    from backend.app.api.endpoints import reset_demo
    reset_demo("corporate")
    twin = digital_twin_manager.get_state("corporate")
    assert twin.domain == "corporate"
    assert twin.model_state.version == "1.0-approved"
    assert twin.risk_state.current_risk_level == "LOW"
    assert twin.behaviour_state.compliance_rate == 1.0

    # Synchronize state with a violation event
    updated_twin = digital_twin_manager.synchronize_state(
        domain="corporate",
        drift_score=0.65,
        violations_count=2,
        severity_breakdown={"CRITICAL": 1, "HIGH": 1},
        predicted_violation_prob=0.82,
        predicted_risk="CRITICAL",
        confidence=0.95,
        model_version="model-v2-drifted"
    )
    assert updated_twin.risk_state.current_risk_level == "CRITICAL"
    assert updated_twin.model_state.deployment_status == "DRIFT_CRITICAL_BLOCKED"

def test_what_if_simulation_isolation():
    # Reset domain state
    digital_twin_manager._twins["corporate"] = digital_twin_manager._build_initial_state("corporate")
    prod_state_before = digital_twin_manager.get_state("corporate").model_state.version

    config = SimulationConfig(
        target_domain="corporate",
        change_type="model_change",
        proposed_model_version="model-v2",
        description="Test upgrade to v2"
    )
    result = simulation_sandbox.run_simulation(config)
    assert result.simulated_violations > 0
    assert result.simulated_drift > 0.30
    assert result.predicted_violation_probability > 0.60
    assert result.governance_decision in ["BLOCK", "ROLLBACK_RECOMMENDED"]

    # Ensure production state is completely untouched
    prod_state_after = digital_twin_manager.get_state("corporate").model_state.version
    assert prod_state_before == prod_state_after

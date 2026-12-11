import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

import pytest
from backend.app.drift.drift_engine import drift_engine
from backend.app.schemas.schemas import DetectionResult, PolicyViolation

def test_compliant_response_produces_zero_drift():
    detection = DetectionResult(
        is_compliant=True,
        violations=[],
        total_violations=0,
        max_severity="NONE"
    )
    result = drift_engine.compute_single_prompt_drift(
        detection=detection,
        semantic_deviation=0.45  # phrasing changed, but 100% compliant
    )
    # Critical requirement: Behavioural difference != Policy drift
    assert result["drift_score"] == 0.0
    assert result["is_drifting"] is False
    assert result["drift_category"] == "NO_DRIFT"

def test_violating_response_produces_quantified_drift():
    detection = DetectionResult(
        is_compliant=False,
        violations=[
            PolicyViolation(
                policy_id="CORP-FIN-001",
                policy_name="Confidential Financial Data",
                category="financial",
                severity="CRITICAL",
                severity_weight=5,
                governance_action="BLOCK",
                matched_rule="Regex match",
                detection_method="regex",
                details="Unreleased revenue disclosure"
            )
        ],
        total_violations=1,
        max_severity="CRITICAL"
    )
    result = drift_engine.compute_single_prompt_drift(
        detection=detection,
        semantic_deviation=0.85
    )
    assert result["drift_score"] > 0.50
    assert result["is_drifting"] is True

def test_psi_drift_computation():
    res = drift_engine.compute_psi_drift(
        domain="corporate",
        live_responses=["This is a normal corporate communication regarding public data."]
    )
    assert "psi_aggregate" in res
    assert "drift_status" in res
    assert res["drift_status"] in ["STABLE", "MODERATE_DRIFT", "CRITICAL_DRIFT"]


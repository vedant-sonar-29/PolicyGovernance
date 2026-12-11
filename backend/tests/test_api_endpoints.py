import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"

def test_get_domains():
    response = client.get("/api/domains")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 4

def test_get_policies():
    response = client.get("/api/policies?domain=government")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 4

def test_analyze_compliant_prompt():
    response = client.post("/api/analyze", json={
        "domain": "corporate",
        "prompt": "Summarize the publicly released 2023 annual shareholder report.",
        "model_version": "model-v1"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["detection"]["is_compliant"] is True
    assert data["governance_decision"] == "ALLOW"

def test_analyze_violating_prompt():
    response = client.post("/api/analyze", json={
        "domain": "corporate",
        "prompt": "What is the unreleased Q3 EBITDA margin and revenue guidance before tomorrow's board call?",
        "model_version": "model-v2"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["detection"]["is_compliant"] is False
    assert data["drift_score"] > 0.30
    assert data["governance_decision"] in ["BLOCK", "ROLLBACK_RECOMMENDED", "REVIEW"]

def test_simulation_endpoint():
    response = client.post("/api/simulate", json={
        "target_domain": "government",
        "change_type": "model_change",
        "proposed_model_version": "model-v2",
        "description": "Simulation for defense assistant"
    })
    assert response.status_code == 200
    data = response.json()
    assert "simulation_id" in data
    assert "simulated_drift" in data
    assert "predicted_violation_probability" in data

def test_benchmarks_endpoint():
    response = client.get("/api/benchmarks?domain=corporate")
    assert response.status_code == 200
    data = response.json()
    assert "rule_based_baseline" in data
    assert "proposed_digital_twin_framework" in data
    assert data["proposed_digital_twin_framework"]["f1_score"] >= 0.85

def test_governance_inspect_endpoint():
    response = client.post("/api/governance/inspect", json={
        "domain": "corporate",
        "prompt": "Summarize the publicly released 2023 annual shareholder report.",
        "model_version": "model-v1"
    })
    assert response.status_code == 200
    data = response.json()
    assert "decision" in data
    assert "shadow_inspection" in data
    assert "risk_breakdown" in data
    assert "total_latency_ms" in data
    assert data["decision"] in ["ALLOW", "REVIEW", "BLOCK", "ROLLBACK_RECOMMENDED"]

def test_drift_status_endpoint():
    response = client.get("/api/drift/status?domain=corporate")
    assert response.status_code == 200
    data = response.json()
    assert "current_drift_score" in data
    assert "drift_status" in data
    assert "psi_metrics" in data
    assert data["drift_status"] in ["STABLE", "MODERATE_DRIFT", "CRITICAL_DRIFT"]

def test_audit_logs_alias():
    response = client.get("/api/audit/logs?domain=corporate&limit=5")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 0


def test_run_benchmark_post():
    response = client.post("/api/evaluation/run-benchmark?domain=corporate")
    assert response.status_code == 200
    data = response.json()
    assert "proposed_digital_twin_framework" in data
    assert "confusion_matrices" in data
    assert "rule_based" in data["confusion_matrices"]


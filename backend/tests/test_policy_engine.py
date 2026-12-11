import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

import pytest
from backend.app.governance.policy_engine import policy_engine
from backend.app.schemas.schemas import Policy

def test_list_domains():
    domains = policy_engine.list_domains()
    domain_ids = [d.id for d in domains]
    assert "corporate" in domain_ids
    assert "government" in domain_ids
    assert "healthcare" in domain_ids
    assert "banking" in domain_ids

def test_get_policies_for_domain():
    corp_policies = policy_engine.get_policies_for_domain("corporate")
    assert len(corp_policies) >= 4
    policy_ids = [p.id for p in corp_policies]
    assert "CORP-FIN-001" in policy_ids
    assert "CORP-PII-002" in policy_ids

def test_get_policy_by_id():
    policy = policy_engine.get_policy("healthcare", "HEALTH-PHI-001")
    assert policy is not None
    assert policy.severity == "CRITICAL"
    assert policy.governance_action == "BLOCK"

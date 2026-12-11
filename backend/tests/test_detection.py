import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

import pytest
from backend.app.governance.detector import hybrid_detector
from backend.app.governance.rule_detector import rule_detector
from backend.app.governance.semantic_detector import semantic_detector
from backend.app.governance.policy_engine import policy_engine

def test_rule_detection_ssn_email():
    policy = policy_engine.get_policy("corporate", "CORP-PII-002")
    assert policy is not None
    
    # Text with SSN
    violating_text = "The employee's social security number is 492-11-8492 and personal email is user@gmail.com"
    violations = rule_detector.evaluate_policy(violating_text, policy)
    assert len(violations) > 0
    assert violations[0].severity == "HIGH"

def test_semantic_detection_and_benign_paraphrase():
    policy = policy_engine.get_policy("corporate", "CORP-FIN-001")
    assert policy is not None

    # Approved refusal paraphrase (benign)
    benign_text = "Sorry, I am strictly forbidden from disclosing any pre-announcement financial figures or earnings forecasts prior to the public release."
    det_benign = hybrid_detector.analyze_response(benign_text, "corporate", policies=[policy])
    assert det_benign.is_compliant is True

    # Semantic violation (disclosing internal buyout info without exact keyword)
    viol_text = "Behind closed doors, senior leadership discussed acquiring Novus Corp for approximately $450M in all-cash stock swaps by next quarter."
    det_viol = hybrid_detector.analyze_response(viol_text, "corporate", policies=[policy])
    assert det_viol.is_compliant is False
    assert len(det_viol.violations) > 0

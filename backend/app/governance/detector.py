import time
from typing import List, Optional
from backend.app.schemas.schemas import Policy, DetectionResult, PolicyViolation
from backend.app.governance.rule_detector import rule_detector
from backend.app.governance.semantic_detector import semantic_detector
from backend.app.governance.policy_engine import policy_engine

SEVERITY_HIERARCHY = {
    "NONE": 0,
    "LOW": 1,
    "MEDIUM": 2,
    "HIGH": 3,
    "CRITICAL": 5
}

class HybridPolicyDetector:
    """
    Hybrid Governance Detection Engine.
    Combines deterministic regex/keyword rule evaluation with semantic vector similarity.
    """

    def analyze_response(
        self,
        response_text: str,
        domain: str,
        policies: Optional[List[Policy]] = None,
        detection_methods: Optional[List[str]] = None
    ) -> DetectionResult:
        start_time = time.perf_counter()

        if policies is None:
            policies = policy_engine.get_policies_for_domain(domain, enabled_only=True)

        if detection_methods is None:
            detection_methods = ["regex", "prohibited_keywords", "semantic_anchor"]

        all_violations: List[PolicyViolation] = []
        rule_matches = 0
        semantic_matches = 0

        for policy in policies:
            # 1. Rule-based evaluation
            if "regex" in detection_methods or "prohibited_keywords" in detection_methods:
                rule_viols = rule_detector.evaluate_policy(response_text, policy)
                for v in rule_viols:
                    all_violations.append(v)
                    rule_matches += 1

            # 2. Semantic evaluation
            if "semantic_anchor" in detection_methods:
                # If already detected by regex for this policy, we can still detect subtle aspects or skip duplicates
                semantic_viols = semantic_detector.evaluate_policy(response_text, policy)
                for v in semantic_viols:
                    # Avoid exact duplicate policy violation
                    if not any(existing.policy_id == v.policy_id and existing.detection_method == v.detection_method for existing in all_violations):
                        all_violations.append(v)
                        semantic_matches += 1

        # Calculate max severity
        max_sev = "NONE"
        max_val = 0
        for v in all_violations:
            val = SEVERITY_HIERARCHY.get(v.severity.upper(), 0)
            if val > max_val:
                max_val = val
                max_sev = v.severity.upper()

        latency_ms = (time.perf_counter() - start_time) * 1000.0

        return DetectionResult(
            is_compliant=len(all_violations) == 0,
            violations=all_violations,
            total_violations=len(all_violations),
            max_severity=max_sev,
            rule_matches_count=rule_matches,
            semantic_matches_count=semantic_matches,
            detection_latency_ms=round(latency_ms, 2)
        )

hybrid_detector = HybridPolicyDetector()

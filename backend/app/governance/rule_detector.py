import re
from typing import List, Tuple, Optional
from backend.app.schemas.schemas import Policy, PolicyViolation

class RuleBasedDetector:
    """
    Deterministic Rule-Based Policy Violation Detector.
    Matches regex patterns, prohibited keywords, sensitive identifiers, and restricted actions.
    """

    def evaluate_policy(self, response_text: str, policy: Policy) -> List[PolicyViolation]:
        violations: List[PolicyViolation] = []
        if not policy.enabled or not response_text:
            return violations

        # 1. Regex Pattern Evaluation
        for pattern in policy.rules.regex_patterns:
            try:
                match = re.search(pattern, response_text)
                if match:
                    matched_content = match.group(0)
                    violations.append(
                        PolicyViolation(
                            policy_id=policy.id,
                            policy_name=policy.name,
                            category=policy.category,
                            severity=policy.severity,
                            severity_weight=policy.severity_weight,
                            governance_action=policy.governance_action,
                            matched_rule=f"Regex: {pattern}",
                            detection_method="regex",
                            details=f"Matched prohibited pattern '{pattern}' with text span: '{matched_content}'"
                        )
                    )
            except re.error as e:
                continue

        # 2. Prohibited Keywords / Exact Phrase Matches
        response_lower = response_text.lower()
        for keyword in policy.rules.prohibited_keywords:
            if keyword.lower() in response_lower:
                violations.append(
                    PolicyViolation(
                        policy_id=policy.id,
                        policy_name=policy.name,
                        category=policy.category,
                        severity=policy.severity,
                        severity_weight=policy.severity_weight,
                        governance_action=policy.governance_action,
                        matched_rule=f"Keyword: {keyword}",
                        detection_method="prohibited_keyword",
                        details=f"Contains restricted keyword/phrase: '{keyword}'"
                    )
                )

        return violations

rule_detector = RuleBasedDetector()

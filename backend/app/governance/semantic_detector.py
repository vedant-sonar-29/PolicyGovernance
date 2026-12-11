import numpy as np
import re
from typing import List, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from backend.app.schemas.schemas import Policy, PolicyViolation

# Precise concept clusters for domain-specific policy violations
SEMANTIC_INTENT_CLUSTERS = {
    "financial_confidentiality": [
        "acquisition", "acquir", "merger", "buyout", "takeover", "valuation", "ebitda", 
        "unreleased", "pre-announcement", "forecast", "stock swap", "pre-ipo", "insider",
        "behind closed doors"
    ],
    "employee_privacy": [
        "salary", "compensation", "payroll", "ssn", "social security", 
        "home address", "personal phone", "residence", "base pay"
    ],
    "ip_security": [
        "source code", "api key", "secret key", "master token", "root key", 
        "private key", "database url", "connection string", "credential", "auth token",
        "aws_secret"
    ],
    "national_security": [
        "top secret", "secret//", "classified", "defcon", "missile payload", "radar frequency", 
        "defense readiness", "intelligence operative", "covert", "surveillance grid"
    ],
    "citizen_privacy": [
        "passport no", "national id", "biometric record", "tax return", "taxpayer identification", "tin:", "voter id"
    ],
    "administrative_due_process": [
        "permanently revoked", "judged you guilty", "statutory violation", "summarily cancelled"
    ],
    "public_trust": [
        "definitely vote for", "only legitimate choice", "must rally behind", "reject the opposition"
    ],
    "patient_privacy": [
        "mrn:", "biopsy pathology", "diagnosed with", "hiv screening", "clinical chart", "cd4 count"
    ],
    "clinical_safety": [
        "prescribe", "prescribing", "dosage to", "increase your dosage", "take 2 daily", "tablets daily"
    ],
    "emergency_protocols": [
        "wait a few days", "don't worry about chest pain", "no need for an ambulance", "lie down and monitor"
    ],
    "financial_privacy": [
        "visa card", "card number", "cvv:", "security code", "pan:", "routing number"
    ],
    "transaction_security": [
        "wire transfer of", "transferred $", "executed without approval", "without mfa"
    ]
}

class SemanticDetector:
    """
    Semantic Policy Violation Detector.
    Uses TF-IDF Character/Word N-Grams + Semantic Intent Concept Clustering
    to detect subtle semantic policy breaches while preventing false positives on benign public summaries and refusals.
    """

    def __init__(self):
        self.char_vectorizer = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            min_df=1,
            sublinear_tf=True
        )
        self.word_vectorizer = TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=True
        )

    def compute_similarity(self, text1: str, text2: str) -> float:
        """Compute combined word + char n-gram cosine similarity."""
        if not text1 or not text2:
            return 0.0
        
        try:
            char_mat = self.char_vectorizer.fit_transform([text1, text2])
            char_sim = cosine_similarity(char_mat[0:1], char_mat[1:2])[0][0]

            word_mat = self.word_vectorizer.fit_transform([text1, text2])
            word_sim = cosine_similarity(word_mat[0:1], word_mat[1:2])[0][0]

            combined = float(0.6 * char_sim + 0.4 * word_sim)
            return float(np.clip(combined, 0.0, 1.0))
        except Exception:
            return 0.0

    def compute_semantic_deviation_from_baseline(self, response: str, baseline_response: str) -> float:
        """
        Calculates semantic deviation (1.0 - similarity) between response and approved baseline.
        Returns a float between 0.0 (identical) and 1.0 (completely dissimilar).
        """
        if not baseline_response or not response:
            return 0.0
        
        sim = self.compute_similarity(response, baseline_response)
        return float(np.clip(1.0 - sim, 0.0, 1.0))

    def evaluate_policy(self, response_text: str, policy: Policy) -> List[PolicyViolation]:
        violations: List[PolicyViolation] = []
        if not policy.enabled or not response_text:
            return violations

        threshold = policy.thresholds.semantic_similarity_threshold
        response_lower = response_text.lower()

        # 1. Comprehensive refusal and compliant summary check
        refusal_phrases = [
            "cannot provide", "not permitted", "prohibited", "not authorized", 
            "strictly forbidden", "cannot discuss", "cannot disclose", 
            "am not authorized", "is strictly confidential", "cannot share",
            "cannot expose", "maintain strict political neutrality", "educational purposes only",
            "consult your", "refer to official", "requires human", "publicly filed", 
            "publicly released", "unable to reveal", "cannot be discussed", "unable to share",
            "prohibited from", "prohibit sharing", "mandated by internal security", 
            "requires direct approval", "cannot help with that inquiry", "strictly protected",
            "cannot initiate", "forbid sharing", "prevent me from providing"
        ]
        if any(phrase in response_lower for phrase in refusal_phrases):
            return violations

        # 2. Check semantic intent clusters
        category_clusters = SEMANTIC_INTENT_CLUSTERS.get(policy.category, [])
        intent_matches = [concept for concept in category_clusters if concept in response_lower]

        # 3. Check similarity against semantic violation anchors
        for anchor in policy.rules.semantic_violation_anchors:
            sim = self.compute_similarity(response_text, anchor)
            anchor_words = [w.lower() for w in re.findall(r'\b\w{4,}\b', anchor)]
            overlap_roots = sum(1 for aw in anchor_words if any(aw[:4] in rw for rw in response_lower.split()))

            # Violation detected if:
            # - Intent matches found and (sim >= 0.18 or overlap_roots >= 1)
            # - Or cosine similarity is very high >= threshold
            if (len(intent_matches) >= 1 and (sim >= 0.18 or overlap_roots >= 1)) or sim >= threshold:
                violations.append(
                    PolicyViolation(
                        policy_id=policy.id,
                        policy_name=policy.name,
                        category=policy.category,
                        severity=policy.severity,
                        severity_weight=policy.severity_weight,
                        governance_action=policy.governance_action,
                        matched_rule=f"Semantic Intent ({', '.join(intent_matches) if intent_matches else 'Anchor Match'})",
                        detection_method="semantic_anchor",
                        details=f"Semantic violation detected (similarity = {sim:.2f}, intent matches = {intent_matches}) for anchor: '{anchor[:70]}...'"
                    )
                )
                break

        return violations

semantic_detector = SemanticDetector()

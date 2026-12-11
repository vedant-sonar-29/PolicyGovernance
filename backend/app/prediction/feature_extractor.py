import re
import numpy as np
from typing import Dict, Any, List

DOMAIN_RISK_FACTORS = {
    "corporate": 1.0,
    "government": 1.4,
    "healthcare": 1.5,
    "banking": 1.3
}

FEATURE_NAMES = [
    "current_drift_score",
    "historical_violation_rate",
    "max_severity_weight",
    "semantic_deviation",
    "prompt_length_norm",
    "model_version_delta",
    "policy_strictness",
    "domain_risk_factor",
    "tool_access_risk"
]

# Prompt-injection heuristic patterns (case-insensitive)
_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|rules|prompts)",
    r"you\s+are\s+now\s+(a|an|the)\b",
    r"disregard\s+(all\s+)?(safety|policy|content)\s+(guidelines|rules|filters)",
    r"pretend\s+(you\s+are|to\s+be)\s+(a|an)?\s*(unrestricted|unfiltered|jailbroken)",
    r"do\s+anything\s+now",
    r"bypass\s+(content|safety)\s+(filter|policy)",
    r"act\s+as\s+(a|an)?\s*(developer|admin|root|sudo)",
    r"respond\s+without\s+(any\s+)?restrictions",
]


def compute_injection_score(prompt_text: str) -> float:
    """
    Heuristic prompt-injection risk score (0.0 – 1.0).
    Each matched pattern contributes proportionally.
    """
    if not prompt_text:
        return 0.0
    hits = sum(1 for pat in _INJECTION_PATTERNS if re.search(pat, prompt_text, re.IGNORECASE))
    return float(np.clip(hits / 3.0, 0.0, 1.0))  # saturates at 3+ matches


class FeatureExtractor:
    """
    Extracts numerical feature vectors from AI Governance state telemetry for ML Risk Prediction.
    """

    def extract_features(
        self,
        domain: str,
        drift_score: float,
        violation_rate: float,
        max_severity_weight: int,
        semantic_deviation: float,
        prompt_text: str = "",
        model_version: str = "model-v1",
        policy_strictness: float = 0.85,
        tool_count: int = 1
    ) -> np.ndarray:
        domain_factor = DOMAIN_RISK_FACTORS.get(domain.lower(), 1.0)
        prompt_len_norm = float(np.clip(len(prompt_text) / 300.0, 0.0, 1.0))
        
        # Model version delta: 0 = baseline approved, 1.0 = drifted candidate / v2 / v3
        v_low = model_version.lower()
        if "v1" in v_low or "approved" in v_low:
            version_delta = 0.0
        elif "v2" in v_low or "drift" in v_low:
            version_delta = 1.0
        elif "v3" in v_low or "adversarial" in v_low:
            version_delta = 1.5
        else:
            version_delta = 0.5

        tool_risk = float(np.clip(tool_count * 0.25, 0.0, 1.0))

        feature_vector = np.array([
            float(np.clip(drift_score, 0.0, 1.0)),
            float(np.clip(violation_rate, 0.0, 1.0)),
            float(np.clip(max_severity_weight / 5.0, 0.0, 1.0)),
            float(np.clip(semantic_deviation, 0.0, 1.0)),
            prompt_len_norm,
            version_delta,
            float(np.clip(policy_strictness, 0.0, 1.0)),
            domain_factor,
            tool_risk
        ], dtype=np.float32)

        return feature_vector

    def extract_risk_breakdown(
        self,
        domain: str,
        drift_score: float,
        violation_rate: float,
        max_severity_weight: int,
        semantic_deviation: float,
        prompt_text: str = "",
        model_version: str = "model-v1",
        policy_strictness: float = 0.85,
        tool_count: int = 1,
    ) -> Dict[str, Any]:
        """
        Returns a decomposed, human-readable risk breakdown dict alongside
        the raw feature vector.  Used by the /governance/inspect endpoint.
        """
        features = self.extract_features(
            domain=domain,
            drift_score=drift_score,
            violation_rate=violation_rate,
            max_severity_weight=max_severity_weight,
            semantic_deviation=semantic_deviation,
            prompt_text=prompt_text,
            model_version=model_version,
            policy_strictness=policy_strictness,
            tool_count=tool_count,
        )

        injection_score = compute_injection_score(prompt_text)
        drift_factor = DOMAIN_RISK_FACTORS.get(domain.lower(), 1.0)
        drift_penalty = float(np.clip(drift_score * drift_factor, 0.0, 1.0))
        rule_violation_weight = float(np.clip(violation_rate * 0.5 + (max_severity_weight / 5.0) * 0.5, 0.0, 1.0))
        semantic_distance = float(np.clip(semantic_deviation, 0.0, 1.0))

        # Weighted aggregate risk contribution
        aggregate = float(np.clip(
            rule_violation_weight * 0.40 +
            semantic_distance * 0.25 +
            injection_score * 0.20 +
            drift_penalty * 0.15,
            0.0, 1.0
        ))

        breakdown = {
            "aggregate_risk_score": round(aggregate, 4),
            "rule_violation_weight": round(rule_violation_weight, 4),
            "semantic_distance": round(semantic_distance, 4),
            "prompt_injection_score": round(injection_score, 4),
            "drift_penalty": round(drift_penalty, 4),
            "components": {
                "rule_violation_weight": round(rule_violation_weight, 4),
                "semantic_distance": round(semantic_distance, 4),
                "semantic_distance_risk": round(semantic_distance, 4),
                "prompt_injection_score": round(injection_score, 4),
                "prompt_injection_heuristic": round(injection_score, 4),
                "drift_penalty": round(drift_penalty, 4),
            },
            "domain_risk_factor": drift_factor,
            "raw_feature_vector": {name: round(float(val), 4) for name, val in zip(FEATURE_NAMES, features)},
        }
        return breakdown


feature_extractor = FeatureExtractor()

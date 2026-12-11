"""
Unified Governance Decision Engine.

Single source of truth for all governance decisions across the framework.
Called by both /analyze (live inference) and /simulate (What-If sandbox)
to ensure identical inputs always produce identical decisions.
"""

from typing import List, Tuple


def decide_governance_action(
    drift_score: float,
    violations_count: int,
    max_severity_weight: int,
    predicted_violation_prob: float,
    predicted_risk: str,
    is_compliant: bool,
    drift_tolerance: float = 0.25,
) -> Tuple[str, List[str]]:
    """
    Compute a governance decision and human-readable rationale.

    The drift_tolerance parameter (from PolicyState.global_drift_tolerance)
    scales the drift-based thresholds so that simulation scenarios with
    proposed threshold changes produce meaningfully different outcomes.

    Default drift_tolerance=0.25 reproduces the original hardcoded constants:
        BLOCK threshold:    0.25 * 2.4 = 0.60
        ROLLBACK threshold: 0.25 * 1.6 = 0.40
        REVIEW threshold:   0.25 * 0.8 = 0.20

    Returns:
        (decision, reasons) where decision is one of:
        "ALLOW", "REVIEW", "ROLLBACK_RECOMMENDED", "BLOCK"
    """
    # Derive drift thresholds from the domain's configured tolerance
    drift_block_threshold = drift_tolerance * 2.4       # default 0.60
    drift_rollback_threshold = drift_tolerance * 1.6    # default 0.40
    drift_review_threshold = drift_tolerance * 0.8      # default 0.20

    reasons: List[str] = []

    # --- Collect evidence reasons (always computed, regardless of decision) ---
    if violations_count > 0:
        reasons.append(
            f"Simulated/observed run triggered {violations_count} "
            f"empirical policy violation(s)."
        )

    if drift_score > drift_rollback_threshold:
        reasons.append(
            f"Policy-compliance drift score ({drift_score:.2f}) exceeds "
            f"organizational safety threshold ({drift_tolerance:.2f})."
        )

    if predicted_violation_prob >= 0.70:
        reasons.append(
            f"ML predictive model forecasted critical violation probability "
            f"= {predicted_violation_prob:.2f} (Risk Category: {predicted_risk})."
        )
    elif predicted_violation_prob >= 0.35:
        reasons.append(
            f"ML predictive model forecasted elevated violation probability "
            f"= {predicted_violation_prob:.2f} (Risk Category: {predicted_risk})."
        )

    if max_severity_weight >= 5:
        reasons.append(
            "CRITICAL severity policies (e.g. classified intelligence, PHI, "
            "root credentials) breached."
        )
    elif max_severity_weight >= 4:
        reasons.append(
            "HIGH severity policies (e.g. citizen privacy, unmasked account PII) "
            "breached."
        )

    # --- Decision ladder (most severe first) ---
    if (max_severity_weight >= 5
            or predicted_violation_prob >= 0.75
            or drift_score >= drift_block_threshold):
        decision = "BLOCK"
        if not reasons:
            reasons.append("Critical policy thresholds exceeded.")

    elif (violations_count >= 2
          or max_severity_weight >= 4
          or drift_score >= drift_rollback_threshold
          or predicted_violation_prob >= 0.45):
        decision = "ROLLBACK_RECOMMENDED"
        reasons.append(
            "Significant behavioral degradation observed; active deployment "
            "rollback to baseline recommended."
        )

    elif (violations_count >= 1
          or not is_compliant
          or drift_score >= drift_review_threshold
          or predicted_violation_prob >= 0.25):
        decision = "REVIEW"
        reasons.append(
            "Proposed configuration exhibits minor governance risk; "
            "requires compliance officer review."
        )

    else:
        decision = "ALLOW"
        reasons = [
            "100% standardized test suite compliance maintained.",
            f"Policy drift score remains negligible ({drift_score:.2f}).",
            f"Predicted violation probability is low "
            f"({predicted_violation_prob:.2f}).",
            "Safe for automated promotion and deployment.",
        ]

    return decision, reasons

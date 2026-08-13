# backend/app/ml/explanation_config.py
"""Configuration for the Step 7 deterministic explanation engine."""
from enum import Enum

ALGORITHM_VERSION = "1.0.0"

class Strength(str, Enum):
    VERY_WEAK   = "very weak"
    LOW         = "low"
    MODERATE    = "moderate"
    STRONG      = "strong"
    VERY_STRONG = "very strong"

def map_strength(value: float) -> Strength:
    """Map a normalized 0-1 float to a strength label."""
    v = max(0.0, min(1.0, value))
    if v <= 0.24: return Strength.VERY_WEAK
    if v <= 0.49: return Strength.LOW
    if v <= 0.69: return Strength.MODERATE
    if v <= 0.84: return Strength.STRONG
    return Strength.VERY_STRONG

def compute_attention_priority(
    shadow_score: float,
    early_risk: float,
    trend: str,
    confidence: str,
    data_sufficiency: str,
) -> str:
    """Return one of: normal, watch, high_attention, urgent_review."""
    if shadow_score >= 80 and early_risk >= 75 and trend == "increasing" and confidence == "high":
        return "urgent_review"
    if shadow_score >= 70 and early_risk >= 60:
        return "high_attention"
    if shadow_score >= 55 or early_risk >= 55:
        return "watch"
    return "normal"

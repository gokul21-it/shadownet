# backend/app/ml/early_risk_config.py
"""Configuration for the Early‑Risk & Trend Intelligence Engine.
All weights must sum to exactly 1.0.
"""
# Component weights (must sum to 1.0)
RECENT_SIGNAL_GROWTH_WEIGHT = 0.25
SHADOW_SCORE_MOMENTUM_WEIGHT = 0.20
REPORTING_FREQUENCY_WEIGHT = 0.15
PERSISTENCE_WEIGHT = 0.15
CURRENT_SHADOW_SCORE_WEIGHT = 0.15
TREND_DIRECTION_WEIGHT = 0.10

# Saturation constant for growth normalization
GROWTH_SATURATION_K = 3.0

# Early‑risk level thresholds (0‑100 scale)
EARLY_RISK_LOW_THRESHOLD = 25
EARLY_RISK_MEDIUM_THRESHOLD = 50
EARLY_RISK_HIGH_THRESHOLD = 75

# Data‑sufficiency thresholds (observations & coverage in hours)
MIN_OBSERVATIONS = 3
MIN_TEMPORAL_COVERAGE_HOURS = 24
LIMITED_DATA_OBSERVATIONS = 4
SUFFICIENT_DATA_OBSERVATIONS = 5
STRONG_DATA_OBSERVATIONS = 8
SUFFICIENT_COVERAGE_HOURS = 48
STRONG_COVERAGE_HOURS = 72

# Algorithm version identifier
EARLY_RISK_ALGORITHM_VERSION = "1.0.0"

def validate_weights() -> None:
    """Validate that the component weights sum to 1.0.
    Raises:
        AssertionError: If the sum is not exactly 1.0.
    """
    total = (
        RECENT_SIGNAL_GROWTH_WEIGHT
        + SHADOW_SCORE_MOMENTUM_WEIGHT
        + REPORTING_FREQUENCY_WEIGHT
        + PERSISTENCE_WEIGHT
        + CURRENT_SHADOW_SCORE_WEIGHT
        + TREND_DIRECTION_WEIGHT
    )
    # Use a tolerance to avoid floating‑point rounding issues
    assert abs(total - 1.0) < 1e-9, f"Early‑risk component weights must sum to 1.0 (got {total})"

# Run validation at import time so mis‑configurations fail fast
validate_weights()

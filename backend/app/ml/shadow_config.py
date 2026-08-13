"""
Centralized Configuration for SHADOWNET Hidden Problem Detection & Shadow Score Engine (Step 5).
"""

# ─── Shadow Score Component Weights (Must sum to 1.0) ─────────────────────────
SIGNAL_VOLUME_WEIGHT: float = 0.20
SIGNAL_DIVERSITY_WEIGHT: float = 0.15
RECURRENCE_WEIGHT: float = 0.15
TREND_WEIGHT: float = 0.15
SEMANTIC_CONSISTENCY_WEIGHT: float = 0.20
LOCATION_CONSISTENCY_WEIGHT: float = 0.15

TOTAL_SHADOW_WEIGHT = round(
    SIGNAL_VOLUME_WEIGHT +
    SIGNAL_DIVERSITY_WEIGHT +
    RECURRENCE_WEIGHT +
    TREND_WEIGHT +
    SEMANTIC_CONSISTENCY_WEIGHT +
    LOCATION_CONSISTENCY_WEIGHT,
    4
)

if TOTAL_SHADOW_WEIGHT != 1.0:
    raise ValueError(f"Shadow Score weights must sum to 1.0 (current sum: {TOTAL_SHADOW_WEIGHT})")

# ─── Algorithm Constants ──────────────────────────────────────────────────────
VOLUME_SATURATION_K: float = 5.0            # K saturation parameter: S(n) = n / (n + K)
RECURRENCE_WINDOW_HOURS: float = 72.0        # Window for calculating signal recurrence across time

# ─── Status & Score Thresholds ────────────────────────────────────────────────
SHADOW_EMERGING_THRESHOLD: float = 50.0      # Score >= 50 -> Emerging Problem
SHADOW_WARNING_THRESHOLD: float = 70.0       # Score >= 70 -> Warning Problem
SHADOW_CRITICAL_THRESHOLD: float = 85.0      # Score >= 85 -> Critical Problem

SHADOW_ALGORITHM_VERSION: str = "1.0.0"      # Version tracking for Shadow Score Engine

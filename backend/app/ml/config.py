"""
Centralized Configuration for SHADOWNET Semantic Similarity & Signal Grouping Engine (Step 4).
"""

# ─── Score Weights (Must sum to 1.0) ──────────────────────────────────────────
TEXT_WEIGHT: float = 0.55
CATEGORY_WEIGHT: float = 0.20
LOCATION_WEIGHT: float = 0.15
TIME_WEIGHT: float = 0.10

# Validate weights sum to 1.0
TOTAL_WEIGHT = round(TEXT_WEIGHT + CATEGORY_WEIGHT + LOCATION_WEIGHT + TIME_WEIGHT, 4)
if TOTAL_WEIGHT != 1.0:
    raise ValueError(f"Similarity weights must sum to 1.0 (current sum: {TOTAL_WEIGHT})")

# ─── Clustering & Similarity Parameters ───────────────────────────────────────
SIMILARITY_THRESHOLD: float = 0.70        # Candidate similarity cutoff score
TIME_WINDOW_HOURS: float = 72.0           # Max time gap for temporal proximity (72 hours)
ANALYSIS_WINDOW_DAYS: int = 7             # Eligible window for batch analysis
MIN_CANDIDATE_GROUP_SIZE: int = 2         # Min signals to form candidate group
ALGORITHM_VERSION: str = "1.0.0"          # Version tracking for candidate group algorithms

# ─── Category Compatibility Map ───────────────────────────────────────────────
# Maps alias or compatible categories
CATEGORY_ALIASES = {
    "wifi_network": "wifi",
    "network": "wifi",
    "internet": "wifi",
}

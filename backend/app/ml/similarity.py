"""
Multi-Factor Signal Similarity Scorer for SHADOWNET (Step 4).
Evaluates Semantic Text, Category, Location, and Temporal Proximity.
"""

from datetime import datetime, timezone
import re
from typing import Optional, List, Dict, Any

from app.ml.config import (
    TEXT_WEIGHT,
    CATEGORY_WEIGHT,
    LOCATION_WEIGHT,
    TIME_WEIGHT,
    SIMILARITY_THRESHOLD,
    TIME_WINDOW_HOURS,
    CATEGORY_ALIASES,
)
from app.ml.embeddings import calculate_semantic_similarity


def canonicalize_category(cat: str) -> str:
    """Normalizes category string using canonical alias mapping."""
    if not cat:
        return ""
    clean = cat.lower().strip()
    return CATEGORY_ALIASES.get(clean, clean)


def categories_compatible(cat_a: str, cat_b: str) -> float:
    """
    Evaluates category compatibility score:
    - 1.0 if canonical categories match
    - 0.0 if categories are incompatible (e.g., wifi vs canteen)
    """
    c_a = canonicalize_category(cat_a)
    c_b = canonicalize_category(cat_b)

    if not c_a or not c_b:
        return 0.0

    return 1.0 if c_a == c_b else 0.0


def locations_compatible(loc_a: Optional[str], loc_b: Optional[str]) -> float:
    """
    Evaluates location compatibility score:
    - 1.0 = exact/strong match
    - 0.7 = partial match (e.g., "lab 2" in "computer lab 2")
    - 0.4 = location missing on one or both sides (neutral)
    - 0.0 = clearly different locations
    """
    if not loc_a or not loc_b:
        return 0.4  # Missing location does not prove signals are unrelated

    norm_a = loc_a.lower().strip()
    norm_b = loc_b.lower().strip()

    if not norm_a or not norm_b:
        return 0.4

    if norm_a == norm_b:
        return 1.0

    # Partial match check (substring or token overlap)
    if norm_a in norm_b or norm_b in norm_a:
        return 0.7

    tokens_a = set(re.findall(r"\b\w+\b", norm_a))
    tokens_b = set(re.findall(r"\b\w+\b", norm_b))

    # Remove generic tokens like "block", "room", "floor", "hall", "lab"
    generic = {"block", "room", "floor", "hall", "lab", "building"}
    specific_a = tokens_a - generic
    specific_b = tokens_b - generic

    if specific_a and specific_b:
        if specific_a.intersection(specific_b):
            return 0.7

    return 0.0


def parse_timestamp(ts_str: Optional[str]) -> Optional[datetime]:
    """Parses ISO timestamp string into timezone-aware datetime."""
    if not ts_str:
        return None
    try:
        clean_ts = ts_str.replace("Z", "+00:00")
        dt = datetime.fromisoformat(clean_ts)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None


def temporal_proximity_score(ts_a_str: Optional[str], ts_b_str: Optional[str]) -> float:
    """
    Evaluates continuous time decay score over TIME_WINDOW_HOURS (72 hours):
    - 1.0 if same time
    - Decays linearly/smoothly to 0.0 at 72 hours
    - 0.0 if time difference > 72 hours
    """
    dt_a = parse_timestamp(ts_a_str)
    dt_b = parse_timestamp(ts_b_str)

    if not dt_a or not dt_b:
        return 0.5  # Neutral if timestamps missing

    diff_seconds = abs((dt_a - dt_b).total_seconds())
    diff_hours = diff_seconds / 3600.0

    if diff_hours >= TIME_WINDOW_HOURS:
        return 0.0

    # Continuous linear time decay from 1.0 at 0 hours to 0.0 at 72 hours
    score = 1.0 - (diff_hours / TIME_WINDOW_HOURS)
    return max(0.0, min(1.0, float(score)))


def compare_signals(signal_a: Dict[str, Any], signal_b: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compares two processed signals across Text, Category, Location, and Time.
    Returns structured pairwise breakdown with weighted combined score and reasons.
    """
    text_a = signal_a.get("normalizedText") or signal_a.get("description") or signal_a.get("message") or ""
    text_b = signal_b.get("normalizedText") or signal_b.get("description") or signal_b.get("message") or ""

    cat_a = signal_a.get("category", "")
    cat_b = signal_b.get("category", "")

    loc_a = signal_a.get("location")
    loc_b = signal_b.get("location")

    time_a = signal_a.get("processedAt") or signal_a.get("createdAt") or signal_a.get("timestamp")
    time_b = signal_b.get("processedAt") or signal_b.get("createdAt") or signal_b.get("timestamp")

    # Component Scores
    sem_sim = calculate_semantic_similarity(text_a, text_b)
    cat_score = categories_compatible(cat_a, cat_b)
    loc_score = locations_compatible(loc_a, loc_b)
    time_score = temporal_proximity_score(time_a, time_b)

    # Weighted Combined Score
    combined_score = round(
        (TEXT_WEIGHT * sem_sim) +
        (CATEGORY_WEIGHT * cat_score) +
        (LOCATION_WEIGHT * loc_score) +
        (TIME_WEIGHT * time_score),
        4
    )

    is_compatible = combined_score >= SIMILARITY_THRESHOLD

    # Generate Human-Readable Reasons
    reasons: List[str] = []
    if sem_sim >= 0.70:
        reasons.append("high semantic similarity")
    elif sem_sim >= 0.45:
        reasons.append("moderate semantic similarity")

    if cat_score == 1.0:
        reasons.append("same category")

    if loc_score == 1.0:
        reasons.append("same location")
    elif loc_score == 0.7:
        reasons.append("partially matching location")

    if time_score >= 0.75:
        reasons.append("submitted within close time window")
    elif time_score > 0.0:
        reasons.append("submitted within 72 hour temporal window")

    return {
        "signalAId": signal_a.get("id") or signal_a.get("signalId", "signal_a"),
        "signalBId": signal_b.get("id") or signal_b.get("signalId", "signal_b"),
        "semanticSimilarity": round(sem_sim, 4),
        "categoryScore": round(cat_score, 4),
        "locationScore": round(loc_score, 4),
        "temporalScore": round(time_score, 4),
        "combinedScore": combined_score,
        "compatible": is_compatible,
        "reasons": reasons,
    }

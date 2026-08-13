"""
Mathematical Shadow Score Engine for SHADOWNET (Step 5).
Derives 6 evidence components and computes a 0-100 Shadow Score representing Evidence Strength of an emerging campus problem.
"""

from datetime import datetime, timezone, timedelta
import re
from typing import List, Dict, Any, Tuple, Literal

from app.ml.shadow_config import (
    SIGNAL_VOLUME_WEIGHT,
    SIGNAL_DIVERSITY_WEIGHT,
    RECURRENCE_WEIGHT,
    TREND_WEIGHT,
    SEMANTIC_CONSISTENCY_WEIGHT,
    LOCATION_CONSISTENCY_WEIGHT,
    VOLUME_SATURATION_K,
    RECURRENCE_WINDOW_HOURS,
    SHADOW_EMERGING_THRESHOLD,
    SHADOW_WARNING_THRESHOLD,
    SHADOW_CRITICAL_THRESHOLD,
    SHADOW_ALGORITHM_VERSION,
)
from app.ml.similarity import parse_timestamp, locations_compatible


def compute_volume_score(count: int) -> float:
    """
    Computes signal volume score using saturation function S(n) = n / (n + K).
    Prevents raw count from growing unbounded.
    Range: [0.0, 1.0]
    """
    if count <= 0:
        return 0.0
    return count / (count + VOLUME_SATURATION_K)


def compute_diversity_score(signals: List[Dict[str, Any]]) -> float:
    """
    Computes signal diversity score based on:
    - Unique word vocabulary across signals
    - Submission time variance
    - Signal ID count
    Range: [0.0, 1.0]
    Does NOT track student identity, IP address, or device fingerprints.
    """
    if not signals:
        return 0.0

    count = len(signals)
    if count == 1:
        return 0.5  # Neutral baseline for single signal

    # Vocabulary diversity
    all_words: List[str] = []
    for sig in signals:
        txt = sig.get("normalizedText") or sig.get("description") or sig.get("message") or ""
        words = re.findall(r"\b\w+\b", txt.lower())
        all_words.extend(words)

    vocab_diversity = len(set(all_words)) / float(len(all_words)) if all_words else 0.5

    # Time variance diversity
    timestamps = [
        parse_timestamp(s.get("processedAt") or s.get("createdAt") or s.get("timestamp"))
        for s in signals
    ]
    valid_ts = [t for t in timestamps if t is not None]

    time_diversity = 0.5
    if len(valid_ts) >= 2:
        time_span_seconds = abs((max(valid_ts) - min(valid_ts)).total_seconds())
        # Spread across minutes/hours indicates independent reporting contexts
        time_diversity = min(1.0, time_span_seconds / (24.0 * 3600.0))

    combined_div = (vocab_diversity * 0.6) + (time_diversity * 0.4)
    return max(0.0, min(1.0, float(combined_div)))


def compute_semantic_consistency_score(candidate_group: Dict[str, Any]) -> float:
    """
    Retrieves semantic consistency score from candidate group average similarity.
    Range: [0.0, 1.0]
    """
    avg_sim = candidate_group.get("averageSimilarity", 0.70)
    return max(0.0, min(1.0, float(avg_sim)))


def compute_location_consistency_score(candidate_group: Dict[str, Any], signals: List[Dict[str, Any]]) -> float:
    """
    Measures location consistency across signals in candidate group.
    Range: [0.0, 1.0]
    """
    if not signals:
        return 0.4

    locations = [s.get("location") for s in signals if s.get("location")]
    if not locations:
        return 0.4  # Missing location does not punish heavily

    rep_loc = candidate_group.get("representativeLocation") or locations[0]

    scores = [locations_compatible(rep_loc, loc) for loc in locations]
    avg_score = sum(scores) / len(scores) if scores else 0.4
    return max(0.0, min(1.0, float(avg_score)))


def compute_recurrence_score(signals: List[Dict[str, Any]]) -> float:
    """
    Measures whether signals recur across distinct time windows.
    Signals spread across multiple days get higher recurrence scores.
    Range: [0.0, 1.0]
    """
    if not signals:
        return 0.0

    timestamps = [
        parse_timestamp(s.get("processedAt") or s.get("createdAt") or s.get("timestamp"))
        for s in signals
    ]
    valid_ts = [t for t in timestamps if t is not None]

    if len(valid_ts) <= 1:
        return 0.3  # Single timestamp baseline

    # Count distinct 12-hour windows in which signals arrived
    window_keys = set(t.strftime("%Y-%m-%d-%H")[:13] for t in valid_ts)
    distinct_days = set(t.strftime("%Y-%m-%d") for t in valid_ts)

    # Recurrence increases with multi-day coverage
    day_score = min(1.0, len(distinct_days) / 3.0)
    window_score = min(1.0, len(window_keys) / 4.0)

    recurrence = (day_score * 0.6) + (window_score * 0.4)
    return max(0.0, min(1.0, float(recurrence)))


def compute_trend(signals: List[Dict[str, Any]]) -> Tuple[Literal["increasing", "stable", "decreasing"], float]:
    """
    Computes time-bucketed signal frequency trend using day-bucket counts and slope comparison.
    Algorithm:
      1. Bucket signals by calendar day.
      2. Compute counts per day bucket.
      3. Compare average count of first-half days vs second-half days.
      4. Slope direction determines trend label; slope magnitude sets trend score.
    - Returns ('increasing', score > 0.5) if later days have more signals
    - Returns ('stable', score = 0.5) if distribution is roughly flat
    - Returns ('decreasing', score < 0.5) if earlier days have more signals
    """
    if not signals or len(signals) < 2:
        return "stable", 0.5

    timestamps = [
        parse_timestamp(s.get("processedAt") or s.get("createdAt") or s.get("timestamp"))
        for s in signals
    ]
    valid_ts = sorted([t for t in timestamps if t is not None])

    if len(valid_ts) < 2:
        return "stable", 0.5

    # Build per-day count buckets
    day_counts: Dict[str, int] = {}
    for t in valid_ts:
        key = t.strftime("%Y-%m-%d")
        day_counts[key] = day_counts.get(key, 0) + 1

    sorted_days = sorted(day_counts.keys())
    n_days = len(sorted_days)

    if n_days < 2:
        # All signals on same day — check sub-day hour buckets
        hour_counts: Dict[str, int] = {}
        for t in valid_ts:
            key = t.strftime("%Y-%m-%d-%H")
            hour_counts[key] = hour_counts.get(key, 0) + 1
        sorted_hours = sorted(hour_counts.keys())
        if len(sorted_hours) < 2:
            return "stable", 0.5
        counts = [hour_counts[h] for h in sorted_hours]
    else:
        counts = [day_counts[d] for d in sorted_days]

    # Compare average of first half vs second half
    mid = len(counts) // 2
    first_avg = sum(counts[:mid]) / float(mid) if mid > 0 else 0.0
    second_avg = sum(counts[mid:]) / float(len(counts) - mid) if (len(counts) - mid) > 0 else 0.0

    diff = second_avg - first_avg
    total_avg = (first_avg + second_avg) / 2.0 if (first_avg + second_avg) > 0 else 1.0
    relative_change = diff / total_avg if total_avg > 0 else 0.0

    if relative_change > 0.15:
        trend_score = min(1.0, 0.55 + min(0.45, abs(relative_change) * 0.5))
        return "increasing", float(round(trend_score, 4))
    elif relative_change < -0.15:
        trend_score = max(0.0, 0.45 - min(0.45, abs(relative_change) * 0.5))
        return "decreasing", float(round(trend_score, 4))
    else:
        return "stable", 0.50


def compute_confidence(count: int, time_span_hours: float, consistency_score: float) -> Literal["low", "medium", "high"]:
    """
    Determines evidence confidence level ('low', 'medium', 'high'):
    - High: count >= 5, time_span >= 24h, high consistency
    - Medium: count >= 3 or moderate time span & consistency
    - Low: count <= 2 or weak consistency
    """
    if count >= 5 and time_span_hours >= 24.0 and consistency_score >= 0.70:
        return "high"
    elif count >= 3 and (time_span_hours >= 12.0 or consistency_score >= 0.65):
        return "medium"
    else:
        return "low"


def compute_problem_severity(signals: List[Dict[str, Any]]) -> Literal["low", "medium", "high", "critical"]:
    """
    Aggregates problem-level severity from signal severities without isolated outlier override.
    """
    if not signals:
        return "medium"

    severities = [s.get("severity", "medium").lower() for s in signals]
    high_count = severities.count("high")
    med_count = severities.count("medium")
    total = len(severities)

    if high_count >= 3 or (high_count / float(total) >= 0.5 and total >= 3):
        return "critical"
    elif high_count >= 1 or med_count >= 2:
        return "high"
    elif med_count >= 1:
        return "medium"
    else:
        return "low"


def calculate_shadow_score(
    candidate_group: Dict[str, Any],
    signals: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Calculates the Shadow Score (0-100) and structured Evidence Summary for a Candidate Group.
    """
    count = len(signals) if signals else candidate_group.get("signalCount", 0)

    # 1. Compute 6 Evidence Component Scores (0.0 to 1.0)
    volume_score = compute_volume_score(count)
    diversity_score = compute_diversity_score(signals)
    sem_consistency_score = compute_semantic_consistency_score(candidate_group)
    loc_consistency_score = compute_location_consistency_score(candidate_group, signals)
    recurrence_score = compute_recurrence_score(signals)
    trend_str, trend_score = compute_trend(signals)

    # 2. Weighted Shadow Score Calculation (0 to 100)
    raw_shadow_score = (
        (volume_score * SIGNAL_VOLUME_WEIGHT) +
        (diversity_score * SIGNAL_DIVERSITY_WEIGHT) +
        (recurrence_score * RECURRENCE_WEIGHT) +
        (trend_score * TREND_WEIGHT) +
        (sem_consistency_score * SEMANTIC_CONSISTENCY_WEIGHT) +
        (loc_consistency_score * LOCATION_CONSISTENCY_WEIGHT)
    ) * 100.0

    shadow_score = round(max(0.0, min(100.0, raw_shadow_score)), 1)

    # 3. Determine Status by Threshold
    if shadow_score >= SHADOW_CRITICAL_THRESHOLD:
        status_str = "critical"
    elif shadow_score >= SHADOW_WARNING_THRESHOLD:
        status_str = "warning"
    elif shadow_score >= SHADOW_EMERGING_THRESHOLD:
        status_str = "emerging"
    else:
        status_str = "candidate"

    # 4. Determine Time Span & Confidence
    timestamps = [
        parse_timestamp(s.get("processedAt") or s.get("createdAt") or s.get("timestamp"))
        for s in signals
    ]
    valid_ts = [t for t in timestamps if t is not None]
    time_span_hours = abs((max(valid_ts) - min(valid_ts)).total_seconds()) / 3600.0 if len(valid_ts) >= 2 else 0.0

    confidence = compute_confidence(count, time_span_hours, sem_consistency_score)
    severity = compute_problem_severity(signals)

    # 5. Build Evidence Summary
    evidence_summary = {
        "signalVolume": {"count": count, "score": round(volume_score, 4)},
        "semanticConsistency": {"score": round(sem_consistency_score, 4)},
        "locationConsistency": {"score": round(loc_consistency_score, 4)},
        "recurrence": {"score": round(recurrence_score, 4)},
        "trend": {"score": round(trend_score, 4)},
        "diversity": {"score": round(diversity_score, 4)},
    }

    return {
        "shadowScore": shadow_score,
        "status": status_str,
        "confidence": confidence,
        "severity": severity,
        "trend": trend_str,
        "evidence": evidence_summary,
        "algorithmVersion": SHADOW_ALGORITHM_VERSION,
    }

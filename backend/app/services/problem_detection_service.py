"""
Problem Detection & Reconciliation Service for SHADOWNET (Step 5).
Maps Candidate Signal Groups to Detected Problem records, maintains score history, and prevents problem duplication.
"""

from datetime import datetime, timezone
from typing import List, Dict, Any, Optional

from app.ml.shadow_config import SHADOW_EMERGING_THRESHOLD, SHADOW_ALGORITHM_VERSION
from app.ml.shadow_score import calculate_shadow_score
from app.ml.similarity import parse_timestamp

# In-memory store for detected problems and score history (synced to Firestore when credentials configured)
_DETECTED_PROBLEMS_STORE: Dict[str, Dict[str, Any]] = {}
_SCORE_HISTORY_STORE: Dict[str, List[Dict[str, Any]]] = {}


CATEGORY_LABELS = {
    "wifi": "Network Connectivity",
    "wifi_network": "Network Connectivity",
    "classroom": "Classroom Facility",
    "laboratory": "Laboratory",
    "canteen": "Canteen",
    "transport": "Transport",
    "library": "Library",
    "infrastructure": "Infrastructure",
    "academic": "Academic",
    "other": "Facility",
}

def generate_problem_title(category: str, location: Optional[str], keywords: List[str]) -> str:
    """
    Generates human-readable title from category and location.
    Does NOT use LLM or expose private student information.
    """
    cat_label = CATEGORY_LABELS.get(category.lower().replace("-", "_"), category.replace("_", " ").title())
    loc_str = location if location else "Campus-wide"
    return f"{loc_str} — {cat_label} Issues"


def generate_problem_description(count: int, location: Optional[str], time_span_days: float, trend: str) -> str:
    """
    Generates concise machine-readable summary from real metrics.
    """
    loc_str = f"around {location}" if location else "across campus"
    days_str = f"over {max(1, round(time_span_days))} days" if time_span_days >= 1 else "within the past 24 hours"

    return (
        f"{count} related weak signals reported {loc_str} {days_str}, "
        f"with high semantic consistency and {trend} frequency."
    )


def generate_evidence_reasons(count: int, sem_score: float, loc_str: Optional[str], time_span_days: float, trend: str) -> List[str]:
    """
    Generates transparent human-readable evidence reasons for Admin explainability.
    """
    reasons: List[str] = [f"{count} related signals detected"]

    if time_span_days >= 1:
        reasons.append(f"Reports spread across {max(1, round(time_span_days))} days")
    else:
        reasons.append("Reports received within a 24 hour window")

    if sem_score >= 0.70:
        reasons.append("High semantic consistency between signals")
    elif sem_score >= 0.50:
        reasons.append("Moderate semantic consistency between signals")

    if loc_str:
        reasons.append(f"Most signals refer to {loc_str}")

    if trend == "increasing":
        reasons.append("Signal frequency is increasing")
    elif trend == "stable":
        reasons.append("Signal frequency is remaining stable")

    return reasons


def process_candidate_group_into_problem(
    candidate_group: Dict[str, Any],
    signals: List[Dict[str, Any]]
) -> Optional[Dict[str, Any]]:
    """
    Analyzes evidence for a Candidate Group and creates or updates a DetectedProblem document.
    Deduplicates using candidateGroupId — repeated analysis updates the existing problem rather than duplicating.
    """
    cg_id = candidate_group.get("id")
    if not cg_id:
        return None

    # Calculate Shadow Score and Evidence
    score_data = calculate_shadow_score(candidate_group, signals)
    shadow_score = score_data["shadowScore"]

    # Candidate groups below SHADOW_EMERGING_THRESHOLD (< 50) remain Candidate Groups (not detected problems)
    if shadow_score < SHADOW_EMERGING_THRESHOLD:
        return None

    category = candidate_group.get("category", "other")
    location = candidate_group.get("representativeLocation")

    # Extract keywords across signals
    keywords: List[str] = candidate_group.get("reasons", [])
    if not keywords and signals:
        for s in signals:
            keywords.extend(s.get("keywords", []))

    title = generate_problem_title(category, location, keywords)

    # Determine time span
    timestamps = [
        parse_timestamp(s.get("processedAt") or s.get("createdAt") or s.get("timestamp"))
        for s in signals
    ]
    valid_ts = [t for t in timestamps if t is not None]
    first_ts = min(valid_ts).isoformat() if valid_ts else candidate_group.get("firstSignalAt", datetime.now(timezone.utc).isoformat())
    last_ts = max(valid_ts).isoformat() if valid_ts else candidate_group.get("lastSignalAt", datetime.now(timezone.utc).isoformat())

    time_span_days = abs((max(valid_ts) - min(valid_ts)).total_seconds()) / (24.0 * 3600.0) if len(valid_ts) >= 2 else 0.0

    description = generate_problem_description(len(signals), location, time_span_days, score_data["trend"])
    reasons = generate_evidence_reasons(
        len(signals),
        score_data["evidence"]["semanticConsistency"]["score"],
        location,
        time_span_days,
        score_data["trend"]
    )

    now_iso = datetime.now(timezone.utc).isoformat()

    # Deduplication Check: Check if problem already exists for this candidateGroupId
    existing_problem_id: Optional[str] = None
    for p_id, p_doc in _DETECTED_PROBLEMS_STORE.items():
        if p_doc.get("candidateGroupId") == cg_id:
            existing_problem_id = p_id
            break

    if existing_problem_id:
        problem_id = existing_problem_id
        created_at = _DETECTED_PROBLEMS_STORE[problem_id].get("createdAt", now_iso)
    else:
        problem_id = f"prob-{cg_id.replace('cg-', '')}"
        created_at = now_iso

    detected_problem = {
        "id": problem_id,
        "candidateGroupId": cg_id,
        "title": title,
        "description": description,
        "category": category,
        "location": location,
        "signalCount": len(signals),
        "firstSignalAt": first_ts,
        "lastSignalAt": last_ts,
        "shadowScore": shadow_score,
        "confidence": score_data["confidence"],
        "severity": score_data["severity"],
        "trend": score_data["trend"],
        "status": score_data["status"],
        "evidence": score_data["evidence"],
        "reasons": reasons,
        "algorithmVersion": SHADOW_ALGORITHM_VERSION,
        "createdAt": created_at,
        "updatedAt": now_iso,
    }

    # Store/Update Detected Problem
    _DETECTED_PROBLEMS_STORE[problem_id] = detected_problem

    # Append entry to Score History
    if problem_id not in _SCORE_HISTORY_STORE:
        _SCORE_HISTORY_STORE[problem_id] = []

    history_entry = {
        "score": shadow_score,
        "status": score_data["status"],
        "trend": score_data["trend"],
        "signalCount": len(signals),
        "calculatedAt": now_iso,
        "algorithmVersion": SHADOW_ALGORITHM_VERSION,
    }
    _SCORE_HISTORY_STORE[problem_id].append(history_entry)

    return detected_problem


def get_detected_problems() -> List[Dict[str, Any]]:
    """Returns all detected problems from store."""
    return list(_DETECTED_PROBLEMS_STORE.values())


def get_detected_problem_by_id(problem_id: str) -> Optional[Dict[str, Any]]:
    """Returns a specific detected problem with score history."""
    prob = _DETECTED_PROBLEMS_STORE.get(problem_id)
    if not prob:
        return None

    history = _SCORE_HISTORY_STORE.get(problem_id, [])
    prob_copy = dict(prob)
    prob_copy["scoreHistory"] = history
    return prob_copy

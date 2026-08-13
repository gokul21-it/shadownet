# backend/app/services/analytics_service.py
"""Step 8 - Admin Analytics Service.

Aggregates real persisted data from Firestore for the Admin Dashboard and Analytics views.
Strictly NO fake data, NO random numbers, and NO hardcoded statistics.
"""
from typing import Dict, Any, List
from app.services import problem_repository as repo

_PRIORITY_WEIGHTS = {
    "urgent_review": 4,
    "high_attention": 3,
    "watch": 2,
    "normal": 1,
}

def get_analytics_summary() -> Dict[str, Any]:
    """Compute aggregate analytics summary directly from stored Firestore problems."""
    problems = repo.list_all()
    total_problems = len(problems)

    # Status distribution
    status_counts = {
        "candidate": 0,
        "emerging": 0,
        "warning": 0,
        "critical": 0,
        "resolved": 0,
    }

    # Category distribution
    category_counts: Dict[str, int] = {}

    # Trend distribution
    trend_counts = {
        "increasing": 0,
        "stable": 0,
        "decreasing": 0,
    }

    # Early Risk distribution
    early_risk_counts = {
        "low": 0,
        "medium": 0,
        "high": 0,
        "critical": 0,
        "insufficient_data": 0,
    }

    # Attention priority distribution
    priority_counts = {
        "normal": 0,
        "watch": 0,
        "high_attention": 0,
        "urgent_review": 0,
    }

    shadow_scores: List[float] = []
    early_risk_scores: List[float] = []
    total_signals = 0

    for p in problems:
        status = p.get("status", "candidate")
        if status in status_counts:
            status_counts[status] += 1

        cat = p.get("category", "other")
        category_counts[cat] = category_counts.get(cat, 0) + 1

        trend = p.get("trend", "stable")
        if trend in trend_counts:
            trend_counts[trend] += 1

        signal_count = p.get("signalCount", 0)
        total_signals += signal_count

        ss = float(p.get("shadowScore", 0.0))
        shadow_scores.append(ss)

        early_risk = p.get("earlyRisk") or {}
        er_level = early_risk.get("level", "insufficient_data")
        if er_level in early_risk_counts:
            early_risk_counts[er_level] += 1
        
        er_score = float(early_risk.get("score", 0.0))
        if er_level != "insufficient_data":
            early_risk_scores.append(er_score)

        explanation = p.get("explanation") or {}
        priority = explanation.get("attentionPriority") or "normal"
        if priority in priority_counts:
            priority_counts[priority] += 1

    avg_shadow_score = round(sum(shadow_scores) / total_problems, 2) if total_problems > 0 else 0.0
    avg_early_risk = round(sum(early_risk_scores) / len(early_risk_scores), 2) if len(early_risk_scores) > 0 else 0.0

    # Deterministic sorting for top prioritized problems
    sorted_problems = sorted(
        problems,
        key=lambda p: (
            _PRIORITY_WEIGHTS.get(((p.get("explanation") or {}).get("attentionPriority", "normal")), 1),
            float((p.get("earlyRisk") or {}).get("score", 0.0)),
            float(p.get("shadowScore", 0.0))
        ),
        reverse=True
    )

    # Format top problems list for quick dashboard rendering
    top_problems = []
    for p in sorted_problems[:10]:
        er = p.get("earlyRisk") or {}
        exp = p.get("explanation") or {}
        top_problems.append({
            "id": p.get("id"),
            "title": p.get("title"),
            "category": p.get("category"),
            "location": p.get("location"),
            "status": p.get("status"),
            "shadowScore": round(float(p.get("shadowScore", 0.0)), 1),
            "earlyRiskScore": round(float(er.get("score", 0.0)), 1),
            "earlyRiskLevel": er.get("level", "insufficient_data"),
            "trend": p.get("trend"),
            "confidence": p.get("confidence"),
            "attentionPriority": exp.get("attentionPriority", "normal"),
            "signalCount": p.get("signalCount", 0),
            "updatedAt": p.get("updatedAt"),
        })

    return {
        "totalDetectedProblems": total_problems,
        "totalSignalsInvolved": total_signals,
        "averageShadowScore": avg_shadow_score,
        "averageEarlyRiskScore": avg_early_risk,
        "statusDistribution": status_counts,
        "categoryDistribution": category_counts,
        "trendDistribution": trend_counts,
        "earlyRiskDistribution": early_risk_counts,
        "attentionPriorityDistribution": priority_counts,
        "problemsRequiringReview": priority_counts["urgent_review"] + priority_counts["high_attention"],
        "topProblems": top_problems,
    }

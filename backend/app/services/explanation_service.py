# backend/app/services/explanation_service.py
"""Step 7 - Deterministic explanation engine.

Converts already-persisted mathematical evidence (Shadow Score, Early Risk,
score/risk history) into a human-readable ProblemExplanation.
NO external LLM is called. NO data is fabricated.
"""
import datetime
from typing import List, Dict, Any, Optional

from app.services import problem_repository as repo
from app.models.explanation import ProblemExplanation, ContributingFactor
from app.ml.explanation_config import ALGORITHM_VERSION, map_strength, compute_attention_priority

# --- Language helpers --------------------------------------------------------

_TREND_SENTENCES = {
    "increasing": "Reporting activity has increased across recent observation periods.",
    "stable":     "Reporting activity has remained relatively stable.",
    "decreasing": "Reporting activity has decreased across recent observation periods.",
}

_CONFIDENCE_SENTENCES = {
    "high":   "Confidence is high because the problem has sufficient historical observations and consistent temporal evidence.",
    "medium": "Confidence is medium because the available history provides useful evidence but remains limited.",
    "low":    "Confidence is low because the available historical evidence is limited or inconsistent.",
}

_DATA_SUFFICIENCY_SENTENCES = {
    "insufficient": "Insufficient data: there are not enough observations or temporal coverage to assess the trajectory reliably.",
    "limited":      "Limited data: early evidence exists, but additional observations would improve confidence.",
    "sufficient":   "Sufficient data: the problem has enough observations and temporal coverage for a meaningful assessment.",
    "strong":       "Strong data coverage: the problem has substantial observations across an extended time period.",
}

_WHAT_SHADOWNET_CANNOT_DETERMINE = [
    "It cannot verify the physical cause automatically.",
    "It cannot identify individual reporters.",
    "It cannot guarantee that every signal describes the same real-world event.",
    "It cannot guarantee that an issue will worsen.",
    "It cannot determine intent behind submissions.",
]

# Evidence field metadata (label, weight) matching existing DetectedProblem.evidence schema
_EVIDENCE_META = [
    ("signalVolume",        "Signal Volume",       0.20),
    ("semanticConsistency", "Semantic Consistency",0.20),
    ("diversity",           "Signal Diversity",    0.15),
    ("recurrence",          "Recurrence",          0.15),
    ("trend",               "Trend",               0.15),
    ("locationConsistency", "Location Consistency",0.15),
]

# --- Core builder ------------------------------------------------------------

def _build_contributing_factors(evidence: Dict[str, Any]) -> List[ContributingFactor]:
    factors: List[ContributingFactor] = []
    for key, label, _weight in _EVIDENCE_META:
        data = evidence.get(key)
        if data is None:
            continue
        score = data.get("score", 0.0) if isinstance(data, dict) else float(data)
        strength = map_strength(score).value
        explanation = _factor_sentence(label, score, strength)
        factors.append(ContributingFactor(
            name=label,
            value=round(score, 4),
            strength=strength,
            explanation=explanation,
        ))
    # Sort by value descending so highest contributors appear first (deterministic)
    factors.sort(key=lambda f: f.value, reverse=True)
    return factors

def _factor_sentence(label: str, score: float, strength: str) -> str:
    return f"{label} shows a {strength} score ({score:.2f}), contributing to the detected pattern."

def _build_evidence_bullets(
    problem: Dict[str, Any],
    factors: List[ContributingFactor],
    early_risk: Dict[str, Any],
) -> List[str]:
    bullets: List[str] = []
    signal_count = problem.get("signalCount", 0)
    if signal_count:
        bullets.append(f"{signal_count} related anonymous signal(s) were observed.")
    location = problem.get("location")
    if location:
        bullets.append(f"Signals are repeatedly associated with {location}.")
    trend = problem.get("trend", "stable")
    bullets.append(_TREND_SENTENCES.get(trend, f"Trend direction: {trend}."))
    # Shadow Score trajectory from score history
    score_history = problem.get("_scoreHistory", [])
    if len(score_history) >= 2:
        first = score_history[0].get("score", 0.0)
        last  = score_history[-1].get("score", 0.0)
        if last > first:
            bullets.append(f"Shadow Score increased from {first:.1f} to {last:.1f} across {len(score_history)} analysis run(s).")
        elif last < first:
            bullets.append(f"Shadow Score decreased from {first:.1f} to {last:.1f} across {len(score_history)} analysis run(s).")
        else:
            bullets.append(f"Shadow Score remained at {last:.1f} across {len(score_history)} analysis run(s).")
    er_level = early_risk.get("level", "").upper()
    if er_level:
        bullets.append(f"Early Risk is currently {er_level}.")
    return bullets

def _build_limitations(problem: Dict[str, Any], score_history: List[Dict], risk_history: List[Dict]) -> List[str]:
    limitations: List[str] = []
    if not problem.get("location"):
        limitations.append("Location evidence is limited because some signals do not contain a location.")
    if len(score_history) < 3:
        limitations.append("The available score history is limited; more analysis runs would improve trend reliability.")
    if len(risk_history) < 2:
        limitations.append("Insufficient historical risk data to establish a reliable risk trajectory.")
    data_suf = problem.get("dataSufficiency", "insufficient")
    if data_suf in {"insufficient", "limited"}:
        limitations.append(_DATA_SUFFICIENCY_SENTENCES.get(data_suf, ""))
    # Always include global limitations
    limitations += _WHAT_SHADOWNET_CANNOT_DETERMINE
    return [l for l in limitations if l]  # remove empty strings

def _build_risk_explanation(trend: str, early_risk: Dict[str, Any]) -> str:
    level = early_risk.get("level", "insufficient_data").upper()
    score = early_risk.get("score", 0.0)
    if not early_risk or early_risk.get("dataSufficiency") in {"insufficient"}:
        return "There is not enough historical evidence to reliably assess the problem's trajectory."
    if level in {"HIGH", "CRITICAL"}:
        return (
            f"Early Risk is {level} (score: {score:.1f}) because recent reporting activity "
            f"has {trend}d, the issue has persisted across multiple observation periods, and "
            f"the Shadow Score has shown positive movement."
        )
    if level == "MEDIUM":
        return (
            f"Early Risk is MEDIUM (score: {score:.1f}). Some evidence of a worsening pattern "
            f"exists, but additional observations are required to confirm the trajectory."
        )
    return (
        f"Early Risk remains LOW (score: {score:.1f}) because recent reporting activity "
        f"is stable and there is limited evidence of worsening."
    )

def _build_summary(problem: Dict[str, Any], attention_priority: str) -> str:
    title = problem.get("title", "Unknown issue")
    category = problem.get("category", "unknown category")
    location = problem.get("location")
    signal_count = problem.get("signalCount", 0)
    trend = problem.get("trend", "stable")
    shadow = problem.get("shadowScore", 0.0)
    early_risk_level = (problem.get("earlyRisk") or {}).get("level", "unknown")
    loc_phrase = f" in {location}" if location else ""
    return (
        f"SHADOWNET detected a recurring {category} issue{loc_phrase}. "
        f"{signal_count} anonymous signal(s) were observed. "
        f"Reporting activity has been {trend}. "
        f"The current Shadow Score is {shadow:.1f}/100, indicating "
        f"{'strong' if shadow >= 70 else 'moderate' if shadow >= 50 else 'limited'} emerging-problem evidence. "
        f"Early Risk is {early_risk_level.upper() if early_risk_level else 'unknown'}."
    )

# --- Public service functions ------------------------------------------------

def generate_explanation_for_one(problem_id: str) -> Dict[str, Any]:
    """Generate (or regenerate) the explanation for a single problem.
    Returns a summary dict with success/failure info.
    """
    problem = repo.get(problem_id)
    if not problem:
        return {"success": False, "problemId": problem_id, "error": "Problem not found"}
    try:
        explanation = _compile_explanation(problem)
        repo.update_explanation(problem_id, explanation.dict())
        return {"success": True, "problemId": problem_id, "explanation": explanation.dict()}
    except Exception as exc:
        return {"success": False, "problemId": problem_id, "error": str(exc)}

def generate_explanation_for_all() -> Dict[str, Any]:
    """Generate explanations for every detected problem.
    Returns aggregate counters.
    """
    problems = repo.list_all()
    analyzed = updated = failures = 0
    for prob in problems:
        analyzed += 1
        result = generate_explanation_for_one(prob["id"])
        if result.get("success"):
            updated += 1
        else:
            failures += 1
    return {
        "success": True,
        "problemsAnalyzed": analyzed,
        "explanationsUpdated": updated,
        "failures": failures,
        "algorithmVersion": ALGORITHM_VERSION,
    }

def get_explanation(problem_id: str) -> Optional[Dict[str, Any]]:
    """Return the stored explanation dict for a problem, or None if absent."""
    return repo.get_explanation(problem_id)

# --- Internal compilation ----------------------------------------------------

def _compile_explanation(problem: Dict[str, Any]) -> ProblemExplanation:
    problem_id = problem["id"]

    # Load sub-collection histories
    score_history = repo.list_score_history(problem_id)
    risk_history  = repo.list_risk_history(problem_id)

    # Attach score history to problem dict for bullet building
    problem["_scoreHistory"] = score_history

    early_risk: Dict[str, Any] = problem.get("earlyRisk") or {}
    evidence: Dict[str, Any] = {}
    raw_ev = problem.get("evidence")
    if raw_ev and isinstance(raw_ev, dict):
        evidence = raw_ev

    trend       = problem.get("trend", "stable")
    confidence  = problem.get("confidence", "low")
    data_suf    = problem.get("dataSufficiency") or early_risk.get("dataSufficiency", "insufficient")
    shadow      = float(problem.get("shadowScore", 0.0))
    er_score    = float(early_risk.get("score", 0.0))

    factors    = _build_contributing_factors(evidence)
    bullets    = _build_evidence_bullets(problem, factors, early_risk)
    limitations = _build_limitations(problem, score_history, risk_history)

    attention_priority = compute_attention_priority(
        shadow_score=shadow,
        early_risk=er_score,
        trend=trend,
        confidence=confidence,
        data_sufficiency=data_suf,
    )

    summary = _build_summary(problem, attention_priority)
    risk_explanation       = _build_risk_explanation(trend, early_risk)
    confidence_explanation = _CONFIDENCE_SENTENCES.get(confidence, "Confidence information unavailable.")
    data_suf_explanation   = _DATA_SUFFICIENCY_SENTENCES.get(data_suf, "Data sufficiency information unavailable.")
    trend_explanation      = _TREND_SENTENCES.get(trend, f"Trend: {trend}.")

    return ProblemExplanation(
        problemId=problem_id,
        title=problem.get("title", "Unnamed Problem"),
        summary=summary,
        problemStatus=problem.get("status", "candidate"),
        shadowScore=round(shadow, 2),
        earlyRiskScore=round(er_score, 2),
        trend=trend,
        confidence=confidence,
        dataSufficiency=data_suf,
        evidence=bullets,
        contributingFactors=factors,
        trendExplanation=trend_explanation,
        riskExplanation=risk_explanation,
        confidenceExplanation=confidence_explanation,
        limitations=limitations,
        generatedAt=datetime.datetime.utcnow().isoformat() + "Z",
        algorithmVersion=ALGORITHM_VERSION,
        attentionPriority=attention_priority,
    )

# backend/tests/test_explanation_engine.py
"""Step 7 - Tests for the deterministic explanation engine.
Tests are self-contained and do NOT call external APIs or modify Firestore.
"""
import pytest
from unittest.mock import patch, MagicMock

from app.ml.explanation_config import map_strength, compute_attention_priority, Strength
from app.models.explanation import ProblemExplanation, ContributingFactor


# --- Strength mapping tests ----------------------------------------------------

def test_strength_very_weak():
    assert map_strength(0.10) == Strength.VERY_WEAK

def test_strength_low():
    assert map_strength(0.30) == Strength.LOW

def test_strength_moderate():
    assert map_strength(0.60) == Strength.MODERATE

def test_strength_strong():
    assert map_strength(0.75) == Strength.STRONG

def test_strength_very_strong():
    assert map_strength(0.90) == Strength.VERY_STRONG

def test_strength_boundary_very_weak_to_low():
    assert map_strength(0.24) == Strength.VERY_WEAK
    assert map_strength(0.25) == Strength.LOW

def test_strength_boundary_strong_to_very_strong():
    assert map_strength(0.84) == Strength.STRONG
    assert map_strength(0.85) == Strength.VERY_STRONG


# --- Attention priority tests --------------------------------------------------

def test_priority_urgent_review():
    assert compute_attention_priority(85, 80, "increasing", "high", "strong") == "urgent_review"

def test_priority_not_urgent_if_trend_stable():
    assert compute_attention_priority(85, 80, "stable", "high", "strong") != "urgent_review"

def test_priority_high_attention():
    assert compute_attention_priority(72, 65, "stable", "medium", "sufficient") == "high_attention"

def test_priority_watch():
    assert compute_attention_priority(58, 40, "stable", "low", "limited") == "watch"

def test_priority_normal():
    assert compute_attention_priority(30, 20, "decreasing", "low", "insufficient") == "normal"


# --- Explanation service (mocked) tests ---------------------------------------

def _make_fake_problem(overrides=None):
    base = {
        "id": "prob-001",
        "candidateGroupId": "cg-001",
        "title": "Network Issue in Computer Lab 2",
        "description": "Repeated reports of network failures.",
        "category": "wifi_network",
        "location": "Computer Lab 2",
        "signalCount": 12,
        "firstSignalAt": "2024-01-01T08:00:00Z",
        "lastSignalAt": "2024-01-07T18:00:00Z",
        "shadowScore": 78.0,
        "confidence": "high",
        "severity": "warning",
        "trend": "increasing",
        "status": "warning",
        "evidence": {
            "signalVolume":        {"score": 0.76, "count": 12},
            "semanticConsistency": {"score": 0.88},
            "diversity":           {"score": 0.63},
            "recurrence":          {"score": 0.81},
            "trend":               {"score": 0.74},
            "locationConsistency": {"score": 0.92},
        },
        "reasons": ["12 signals in similar category"],
        "algorithmVersion": "1.0.0",
        "createdAt": "2024-01-01T08:00:00Z",
        "updatedAt": "2024-01-07T18:00:00Z",
        "earlyRisk": {
            "score": 83.0,
            "level": "high",
            "dataSufficiency": "strong",
        },
        "dataSufficiency": "strong",
    }
    if overrides:
        base.update(overrides)
    return base


@patch("app.services.explanation_service.repo.get")
@patch("app.services.explanation_service.repo.list_score_history")
@patch("app.services.explanation_service.repo.list_risk_history")
@patch("app.services.explanation_service.repo.update_explanation")
def test_generate_high_semantic(mock_update, mock_risk, mock_score, mock_get):
    """High semantic consistency produces a very strong explanation."""
    mock_get.return_value = _make_fake_problem()
    mock_score.return_value = [{"score": 60.0, "calculatedAt": "2024-01-01T00:00:00Z"},
                                {"score": 78.0, "calculatedAt": "2024-01-07T00:00:00Z"}]
    mock_risk.return_value = [{"score": 83.0, "calculatedAt": "2024-01-07T00:00:00Z"}]
    mock_update.return_value = None

    from app.services.explanation_service import _compile_explanation
    exp = _compile_explanation(_make_fake_problem())
    assert isinstance(exp, ProblemExplanation)
    semantic = next((f for f in exp.contributingFactors if f.name == "Semantic Consistency"), None)
    assert semantic is not None
    assert semantic.strength in ("strong", "very strong")


@patch("app.services.explanation_service.repo.get")
@patch("app.services.explanation_service.repo.list_score_history")
@patch("app.services.explanation_service.repo.list_risk_history")
@patch("app.services.explanation_service.repo.update_explanation")
def test_generate_low_semantic(mock_update, mock_risk, mock_score, mock_get):
    """Low semantic consistency produces a low/moderate explanation."""
    prob = _make_fake_problem()
    prob["evidence"]["semanticConsistency"] = {"score": 0.40}
    mock_get.return_value = prob
    mock_score.return_value = []
    mock_risk.return_value = []
    mock_update.return_value = None

    from app.services.explanation_service import _compile_explanation
    exp = _compile_explanation(prob)
    semantic = next((f for f in exp.contributingFactors if f.name == "Semantic Consistency"), None)
    assert semantic is not None
    assert semantic.strength in ("low", "very weak")


def test_increasing_trend_explanation():
    from app.services.explanation_service import _TREND_SENTENCES
    sentence = _TREND_SENTENCES["increasing"]
    assert "increased" in sentence.lower()


def test_stable_trend_explanation():
    from app.services.explanation_service import _TREND_SENTENCES
    sentence = _TREND_SENTENCES["stable"]
    assert "stable" in sentence.lower()


def test_decreasing_trend_explanation():
    from app.services.explanation_service import _TREND_SENTENCES
    sentence = _TREND_SENTENCES["decreasing"]
    assert "decreased" in sentence.lower()


def test_confidence_high_explanation():
    from app.services.explanation_service import _CONFIDENCE_SENTENCES
    assert "high" in _CONFIDENCE_SENTENCES["high"].lower()


def test_confidence_low_explanation():
    from app.services.explanation_service import _CONFIDENCE_SENTENCES
    assert "low" in _CONFIDENCE_SENTENCES["low"].lower()


def test_data_sufficiency_insufficient():
    from app.services.explanation_service import _DATA_SUFFICIENCY_SENTENCES
    s = _DATA_SUFFICIENCY_SENTENCES["insufficient"]
    assert "insufficient" in s.lower()


def test_data_sufficiency_strong():
    from app.services.explanation_service import _DATA_SUFFICIENCY_SENTENCES
    s = _DATA_SUFFICIENCY_SENTENCES["strong"]
    assert "strong" in s.lower()


@patch("app.services.explanation_service.repo.get")
@patch("app.services.explanation_service.repo.list_score_history")
@patch("app.services.explanation_service.repo.list_risk_history")
@patch("app.services.explanation_service.repo.update_explanation")
def test_no_probability_claims(mock_update, mock_risk, mock_score, mock_get):
    """Explanation must never contain the word probability."""
    mock_get.return_value = _make_fake_problem()
    mock_score.return_value = []
    mock_risk.return_value = []
    mock_update.return_value = None

    from app.services.explanation_service import _compile_explanation
    exp = _compile_explanation(_make_fake_problem())
    full_text = exp.summary + exp.trendExplanation + exp.riskExplanation + exp.confidenceExplanation
    assert "probability" not in full_text.lower()
    assert "guaranteed" not in full_text.lower()


@patch("app.services.explanation_service.repo.get")
@patch("app.services.explanation_service.repo.list_score_history")
@patch("app.services.explanation_service.repo.list_risk_history")
@patch("app.services.explanation_service.repo.update_explanation")
def test_no_student_identity(mock_update, mock_risk, mock_score, mock_get):
    """Explanation must not expose any student identity."""
    mock_get.return_value = _make_fake_problem()
    mock_score.return_value = []
    mock_risk.return_value = []
    mock_update.return_value = None

    from app.services.explanation_service import _compile_explanation
    exp = _compile_explanation(_make_fake_problem())
    full_text = " ".join([exp.summary] + exp.evidence + exp.limitations)
    forbidden = ["student name", "email", "phone", "student id", "ip address", "gps", "device id"]
    for word in forbidden:
        assert word not in full_text.lower(), f"Found forbidden term: {word}"


@patch("app.services.explanation_service.repo.get")
@patch("app.services.explanation_service.repo.list_score_history")
@patch("app.services.explanation_service.repo.list_risk_history")
@patch("app.services.explanation_service.repo.update_explanation")
def test_deterministic_output(mock_update, mock_risk, mock_score, mock_get):
    """Same input must produce identical explanation output (no randomness)."""
    prob = _make_fake_problem()
    mock_get.return_value = prob
    mock_score.return_value = []
    mock_risk.return_value = []
    mock_update.return_value = None

    from app.services.explanation_service import _compile_explanation
    exp1 = _compile_explanation(prob)
    exp2 = _compile_explanation(prob)
    assert exp1.summary == exp2.summary
    assert exp1.trendExplanation == exp2.trendExplanation
    assert exp1.attentionPriority == exp2.attentionPriority


@patch("app.services.explanation_service.repo.get")
@patch("app.services.explanation_service.repo.list_score_history")
@patch("app.services.explanation_service.repo.list_risk_history")
@patch("app.services.explanation_service.repo.update_explanation")
def test_missing_location_produces_limitation(mock_update, mock_risk, mock_score, mock_get):
    """If location is absent, a location limitation should appear."""
    prob = _make_fake_problem({"location": None})
    mock_get.return_value = prob
    mock_score.return_value = []
    mock_risk.return_value = []
    mock_update.return_value = None

    from app.services.explanation_service import _compile_explanation
    exp = _compile_explanation(prob)
    combined = " ".join(exp.limitations).lower()
    assert "location" in combined


@patch("app.services.explanation_service.repo.get")
@patch("app.services.explanation_service.repo.list_score_history")
@patch("app.services.explanation_service.repo.list_risk_history")
@patch("app.services.explanation_service.repo.update_explanation")
def test_high_early_risk_explanation(mock_update, mock_risk, mock_score, mock_get):
    """High early risk should produce a HIGH risk explanation."""
    prob = _make_fake_problem({"earlyRisk": {"score": 83.0, "level": "high", "dataSufficiency": "strong"}})
    mock_get.return_value = prob
    mock_score.return_value = []
    mock_risk.return_value = []
    mock_update.return_value = None

    from app.services.explanation_service import _compile_explanation
    exp = _compile_explanation(prob)
    assert "high" in exp.riskExplanation.lower()


@patch("app.services.explanation_service.repo.get")
@patch("app.services.explanation_service.repo.list_score_history")
@patch("app.services.explanation_service.repo.list_risk_history")
@patch("app.services.explanation_service.repo.update_explanation")
def test_low_early_risk_explanation(mock_update, mock_risk, mock_score, mock_get):
    """Low early risk should not produce a high-risk explanation."""
    prob = _make_fake_problem({"earlyRisk": {"score": 18.0, "level": "low", "dataSufficiency": "limited"}})
    mock_get.return_value = prob
    mock_score.return_value = []
    mock_risk.return_value = []
    mock_update.return_value = None

    from app.services.explanation_service import _compile_explanation
    exp = _compile_explanation(prob)
    assert "low" in exp.riskExplanation.lower()
    assert "high" not in exp.riskExplanation.lower().replace("enough", "")


@patch("app.services.explanation_service.repo.get")
@patch("app.services.explanation_service.repo.list_score_history")
@patch("app.services.explanation_service.repo.list_risk_history")
@patch("app.services.explanation_service.repo.update_explanation")
def test_explanation_has_algorithm_version(mock_update, mock_risk, mock_score, mock_get):
    mock_get.return_value = _make_fake_problem()
    mock_score.return_value = []
    mock_risk.return_value = []
    mock_update.return_value = None

    from app.services.explanation_service import _compile_explanation
    exp = _compile_explanation(_make_fake_problem())
    assert exp.algorithmVersion == "1.0.0"


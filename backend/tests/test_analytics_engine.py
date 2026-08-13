# backend/tests/test_analytics_engine.py
"""Step 8 - Tests for Admin Analytics Engine.
Verifies aggregation, counting, sorting, and absence of fake data.
"""
import pytest
from unittest.mock import patch
from app.services.analytics_service import get_analytics_summary

def _make_fake_problems():
    return [
        {
            "id": "prob-001",
            "title": "Wi-Fi Lag in Library",
            "category": "wifi_network",
            "status": "warning",
            "shadowScore": 75.0,
            "signalCount": 8,
            "trend": "increasing",
            "confidence": "high",
            "earlyRisk": {"score": 80.0, "level": "high"},
            "explanation": {"attentionPriority": "high_attention"},
            "updatedAt": "2024-01-05T10:00:00Z"
        },
        {
            "id": "prob-002",
            "title": "Canteen Food Quality",
            "category": "canteen",
            "status": "emerging",
            "shadowScore": 55.0,
            "signalCount": 4,
            "trend": "stable",
            "confidence": "medium",
            "earlyRisk": {"score": 40.0, "level": "medium"},
            "explanation": {"attentionPriority": "watch"},
            "updatedAt": "2024-01-04T10:00:00Z"
        },
        {
            "id": "prob-003",
            "title": "Lab 2 Server Crash",
            "category": "laboratory",
            "status": "critical",
            "shadowScore": 90.0,
            "signalCount": 15,
            "trend": "increasing",
            "confidence": "high",
            "earlyRisk": {"score": 92.0, "level": "critical"},
            "explanation": {"attentionPriority": "urgent_review"},
            "updatedAt": "2024-01-06T10:00:00Z"
        }
    ]

@patch("app.services.analytics_service.repo.list_all")
def test_analytics_summary_counts(mock_list):
    mock_list.return_value = _make_fake_problems()

    res = get_analytics_summary()

    assert res["totalDetectedProblems"] == 3
    assert res["totalSignalsInvolved"] == 27
    assert res["statusDistribution"]["warning"] == 1
    assert res["statusDistribution"]["emerging"] == 1
    assert res["statusDistribution"]["critical"] == 1
    assert res["categoryDistribution"]["wifi_network"] == 1
    assert res["categoryDistribution"]["canteen"] == 1
    assert res["categoryDistribution"]["laboratory"] == 1
    assert res["trendDistribution"]["increasing"] == 2
    assert res["trendDistribution"]["stable"] == 1
    assert res["problemsRequiringReview"] == 2  # 1 urgent_review + 1 high_attention

@patch("app.services.analytics_service.repo.list_all")
def test_analytics_top_problems_sorting(mock_list):
    mock_list.return_value = _make_fake_problems()

    res = get_analytics_summary()
    top = res["topProblems"]

    assert len(top) == 3
    # Top problem should be urgent_review (prob-003)
    assert top[0]["id"] == "prob-003"
    assert top[0]["attentionPriority"] == "urgent_review"
    # Second should be high_attention (prob-001)
    assert top[1]["id"] == "prob-001"
    assert top[1]["attentionPriority"] == "high_attention"
    # Third should be watch (prob-002)
    assert top[2]["id"] == "prob-002"
    assert top[2]["attentionPriority"] == "watch"

@patch("app.services.analytics_service.repo.list_all")
def test_empty_analytics_summary(mock_list):
    mock_list.return_value = []

    res = get_analytics_summary()

    assert res["totalDetectedProblems"] == 0
    assert res["totalSignalsInvolved"] == 0
    assert res["averageShadowScore"] == 0.0
    assert res["averageEarlyRiskScore"] == 0.0
    assert res["problemsRequiringReview"] == 0
    assert len(res["topProblems"]) == 0

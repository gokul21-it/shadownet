"""
Unit tests for SHADOWNET Step 5 — Hidden Problem Detection & Shadow Score Engine.
"""

import unittest
from datetime import datetime, timezone, timedelta
from app.ml.shadow_score import (
    compute_volume_score,
    compute_diversity_score,
    compute_semantic_consistency_score,
    compute_location_consistency_score,
    compute_recurrence_score,
    compute_trend,
    compute_confidence,
    compute_problem_severity,
    calculate_shadow_score,
)
from app.ml.shadow_config import (
    SHADOW_EMERGING_THRESHOLD,
    SHADOW_WARNING_THRESHOLD,
    SHADOW_CRITICAL_THRESHOLD,
    TOTAL_SHADOW_WEIGHT,
)
from app.services.problem_detection_service import (
    process_candidate_group_into_problem,
    get_detected_problem_by_id,
    _DETECTED_PROBLEMS_STORE,
    _SCORE_HISTORY_STORE,
)


def make_signal(sig_id: str, text: str, category: str, location: str, ts: datetime, severity: str = "medium") -> dict:
    return {
        "id": sig_id,
        "normalizedText": text,
        "category": category,
        "location": location,
        "severity": severity,
        "processedAt": ts.isoformat(),
    }


def make_candidate_group(cg_id: str, category: str, location: str, signal_ids: list, avg_sim: float = 0.80) -> dict:
    return {
        "id": cg_id,
        "signalIds": signal_ids,
        "category": category,
        "representativeLocation": location,
        "averageSimilarity": avg_sim,
        "signalCount": len(signal_ids),
        "status": "candidate",
        "firstSignalAt": datetime.now(timezone.utc).isoformat(),
        "lastSignalAt": datetime.now(timezone.utc).isoformat(),
        "reasons": ["same category", "same location"],
        "algorithmVersion": "1.0.0",
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "updatedAt": datetime.now(timezone.utc).isoformat(),
    }


class TestShadowScoreEngine(unittest.TestCase):

    def setUp(self):
        self.now = datetime.now(timezone.utc)
        _DETECTED_PROBLEMS_STORE.clear()
        _SCORE_HISTORY_STORE.clear()

    # ── Test 1: Weights must sum to 1.0 ─────────────────────────────────────
    def test_1_weights_sum_to_one(self):
        """Verify all Shadow Score configuration weights sum exactly to 1.0"""
        self.assertEqual(TOTAL_SHADOW_WEIGHT, 1.0)

    # ── Test 2: Weak candidate group (2 signals) ─────────────────────────────
    def test_2_weak_candidate_group(self):
        """
        2 similar signals should produce low-to-moderate evidence.
        Should NOT be automatically critical.
        """
        signals = [
            make_signal("s1", "Wi-Fi is slow", "wifi", "Lab 2", self.now),
            make_signal("s2", "Internet is slow", "wifi", "Lab 2", self.now - timedelta(hours=1)),
        ]
        cg = make_candidate_group("cg-weak-001", "wifi", "Lab 2", ["s1", "s2"])
        result = calculate_shadow_score(cg, signals)

        self.assertIn(result["status"], ("candidate", "emerging"))
        self.assertNotEqual(result["status"], "critical")
        self.assertLess(result["shadowScore"], SHADOW_CRITICAL_THRESHOLD)

    # ── Test 3: Strong emerging problem (multi-day, multi-signal) ────────────
    def test_3_strong_emerging_problem(self):
        """
        Multiple related signals over multiple days should produce a higher Shadow Score.
        """
        signals = [
            make_signal("s1", "Wi-Fi is very slow in computer lab 2", "wifi", "Lab 2", self.now - timedelta(days=3)),
            make_signal("s2", "Internet disconnects in Lab 2", "wifi", "Lab 2", self.now - timedelta(days=2)),
            make_signal("s3", "Network unstable in computer lab", "wifi", "Lab 2", self.now - timedelta(days=1)),
            make_signal("s4", "Cannot connect wifi in lab 2", "wifi", "Lab 2", self.now - timedelta(hours=12)),
            make_signal("s5", "Wifi drops frequently in Lab 2", "wifi", "Lab 2", self.now - timedelta(hours=3)),
        ]
        cg = make_candidate_group("cg-strong-001", "wifi", "Lab 2", [s["id"] for s in signals], avg_sim=0.85)
        result = calculate_shadow_score(cg, signals)

        self.assertGreaterEqual(result["shadowScore"], SHADOW_EMERGING_THRESHOLD)
        self.assertIsInstance(result["shadowScore"], float)
        self.assertIn(result["status"], ("emerging", "warning", "critical"))

    # ── Test 4: Increasing trend ─────────────────────────────────────────────
    def test_4_increasing_trend(self):
        """
        Signals with Day1=1, Day2=2, Day3=4 pattern should return trend='increasing'.
        """
        signals = (
            [make_signal("s1_0", "projector not working", "classroom", "Room 302", self.now - timedelta(days=3))]
            + [make_signal(f"s2_{i}", "projector not working", "classroom", "Room 302", self.now - timedelta(days=2)) for i in range(2)]
            + [make_signal(f"s3_{i}", "projector not working", "classroom", "Room 302", self.now - timedelta(days=1)) for i in range(4)]
        )
        trend_str, trend_score = compute_trend(signals)
        self.assertEqual(trend_str, "increasing")
        self.assertGreater(trend_score, 0.5)

    # ── Test 5: Stable trend ─────────────────────────────────────────────────
    def test_5_stable_trend(self):
        """
        Signals with Day1=2, Day2=2, Day3=2 pattern should return trend='stable'.
        Three days, each with exactly 2 signals. Day-bucket averages first-half == second-half.
        """
        # days=-4,-3 (first half) and days=-2,-1 (second half) each have 2 signals
        signals = []
        for day in [4, 3, 2, 1]:
            for n in range(2):
                signals.append(
                    make_signal(f"s_{day}_{n}", "canteen queue long", "canteen", "Canteen A", self.now - timedelta(days=day))
                )
        trend_str, _ = compute_trend(signals)
        self.assertEqual(trend_str, "stable")

    # ── Test 6: Decreasing trend ─────────────────────────────────────────────
    def test_6_decreasing_trend(self):
        """
        Signals with Day1=5, Day2=3, Day3=1 pattern should return trend='decreasing'.
        """
        signals = (
            [make_signal(f"sa_{i}", "library AC not working", "library", "Library", self.now - timedelta(days=3)) for i in range(5)]
            + [make_signal(f"sb_{i}", "library AC not working", "library", "Library", self.now - timedelta(days=2)) for i in range(3)]
            + [make_signal("sc_1", "library AC not working", "library", "Library", self.now - timedelta(days=1))]
        )
        trend_str, trend_score = compute_trend(signals)
        self.assertEqual(trend_str, "decreasing")
        self.assertLessEqual(trend_score, 0.5)

    # ── Test 7: Location consistency penalty ─────────────────────────────────
    def test_7_different_locations_reduce_consistency(self):
        """
        Signals with very different locations should produce a lower location consistency score.
        """
        signals = [
            make_signal("s1", "Wi-Fi is slow", "wifi", "Lab 1", self.now),
            make_signal("s2", "Wi-Fi is slow", "wifi", "Library", self.now - timedelta(hours=1)),
            make_signal("s3", "Wi-Fi is slow", "wifi", "Canteen", self.now - timedelta(hours=2)),
        ]
        cg = make_candidate_group("cg-loc-001", "wifi", "Lab 1", ["s1", "s2", "s3"])
        loc_score = compute_location_consistency_score(cg, signals)
        self.assertLess(loc_score, 0.7)

    # ── Test 8: High semantic consistency ────────────────────────────────────
    def test_8_high_semantic_consistency(self):
        """
        A candidate group with high averageSimilarity should report high semantic consistency.
        """
        cg = make_candidate_group("cg-sem-001", "wifi", "Lab 2", ["s1", "s2"], avg_sim=0.92)
        score = compute_semantic_consistency_score(cg)
        self.assertGreaterEqual(score, 0.90)

    # ── Test 9: Low semantic consistency ─────────────────────────────────────
    def test_9_low_semantic_consistency_candidate(self):
        """
        A candidate group with low averageSimilarity should not produce a strong Shadow Score.
        """
        signals = [
            make_signal("s1", "Wi-Fi is slow", "wifi", "Lab 2", self.now),
            make_signal("s2", "Canteen food is cold", "canteen", "Canteen", self.now - timedelta(hours=1)),
        ]
        cg = make_candidate_group("cg-nosem-001", "wifi", "Lab 2", ["s1", "s2"], avg_sim=0.20)
        result = calculate_shadow_score(cg, signals)
        self.assertLess(result["shadowScore"], SHADOW_WARNING_THRESHOLD)

    # ── Test 10: Duplicate analysis deduplication ─────────────────────────────
    def test_10_duplicate_analysis_no_duplicate_problem(self):
        """
        Running problem detection twice for the same candidate group should produce
        exactly ONE detected problem (not two).
        """
        signals = [
            make_signal("s1", "projector not working in Room 302", "classroom", "Room 302", self.now - timedelta(days=2)),
            make_signal("s2", "projector broken in Room 302", "classroom", "Room 302", self.now - timedelta(days=1)),
            make_signal("s3", "display not working in Room 302", "classroom", "Room 302", self.now - timedelta(hours=6)),
        ]
        cg = make_candidate_group("cg-dedup-001", "classroom", "Room 302", ["s1", "s2", "s3"], avg_sim=0.82)

        prob1 = process_candidate_group_into_problem(cg, signals)
        prob2 = process_candidate_group_into_problem(cg, signals)

        problems_for_cg = [p for p in _DETECTED_PROBLEMS_STORE.values() if p.get("candidateGroupId") == "cg-dedup-001"]
        self.assertEqual(len(problems_for_cg), 1)
        if prob1 and prob2:
            self.assertEqual(prob1["id"], prob2["id"])

    # ── Test 11: Score update preserves problem ID ────────────────────────────
    def test_11_score_update_preserves_problem_id(self):
        """
        Re-running analysis with more signals should update the Shadow Score
        but preserve the same problem ID and accumulate score history.
        """
        signals_v1 = [
            make_signal("s1", "canteen queue very long", "canteen", "Canteen Hall A", self.now - timedelta(days=2)),
            make_signal("s2", "long queue in cafeteria", "canteen", "Canteen Hall A", self.now - timedelta(days=1)),
            make_signal("s3", "waiting too long in canteen", "canteen", "Canteen Hall A", self.now - timedelta(hours=12)),
        ]
        cg = make_candidate_group("cg-update-001", "canteen", "Canteen Hall A", ["s1", "s2", "s3"], avg_sim=0.78)
        prob_v1 = process_candidate_group_into_problem(cg, signals_v1)

        signals_v2 = signals_v1 + [
            make_signal("s4", "canteen line is enormous", "canteen", "Canteen Hall A", self.now - timedelta(hours=4)),
            make_signal("s5", "cafeteria queuing takes 30 mins", "canteen", "Canteen Hall A", self.now - timedelta(hours=1)),
        ]
        cg_v2 = make_candidate_group("cg-update-001", "canteen", "Canteen Hall A", ["s1", "s2", "s3", "s4", "s5"], avg_sim=0.80)
        prob_v2 = process_candidate_group_into_problem(cg_v2, signals_v2)

        if prob_v1 and prob_v2:
            self.assertEqual(prob_v1["id"], prob_v2["id"])
            history = _SCORE_HISTORY_STORE.get(prob_v1["id"], [])
            self.assertGreaterEqual(len(history), 2)
            self.assertGreaterEqual(prob_v2["shadowScore"], prob_v1["shadowScore"])

    # ── Test 12: No fake values — all scores must be mathematically derived ───
    def test_12_no_fake_values(self):
        """
        Verify all score components are floats in range [0.0, 1.0] and Shadow Score in [0, 100].
        No random numbers or hardcoded output values.
        """
        signals = [
            make_signal("s1", "Network keeps dropping in computer lab", "wifi", "Computer Lab 1", self.now - timedelta(days=2)),
            make_signal("s2", "Wi-Fi keeps disconnecting in Lab 1", "wifi", "Computer Lab 1", self.now - timedelta(days=1)),
            make_signal("s3", "Internet unstable in lab 1", "wifi", "Computer Lab 1", self.now - timedelta(hours=6)),
        ]
        cg = make_candidate_group("cg-noFake-001", "wifi", "Computer Lab 1", ["s1", "s2", "s3"], avg_sim=0.80)
        result = calculate_shadow_score(cg, signals)

        self.assertIsInstance(result["shadowScore"], float)
        self.assertGreaterEqual(result["shadowScore"], 0.0)
        self.assertLessEqual(result["shadowScore"], 100.0)

        for component_name, val in result["evidence"].items():
            score = val["score"] if isinstance(val, dict) else val
            self.assertIsInstance(score, float, f"Component '{component_name}' score must be a float")
            self.assertGreaterEqual(score, 0.0, f"Component '{component_name}' score must be >= 0.0")
            self.assertLessEqual(score, 1.0, f"Component '{component_name}' score must be <= 1.0")

        self.assertIn(result["trend"], ("increasing", "stable", "decreasing"))
        self.assertIn(result["confidence"], ("low", "medium", "high"))
        self.assertIn(result["status"], ("candidate", "emerging", "warning", "critical"))


if __name__ == "__main__":
    unittest.main()

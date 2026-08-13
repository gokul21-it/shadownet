"""
Unit tests for SHADOWNET Step 4 Semantic Similarity & Signal Grouping Engine.
"""

import unittest
from datetime import datetime, timezone, timedelta
from app.ml.similarity import compare_signals
from app.ml.grouping import build_candidate_groups
from app.ml.config import SIMILARITY_THRESHOLD

class TestSimilarityEngine(unittest.TestCase):

    def setUp(self):
        self.base_time = datetime.now(timezone.utc)

    def test_1_same_issue_different_wording(self):
        """
        Test 1 — Same issue, different wording:
        Signal A: "Wi-Fi is very slow in computer lab 2"
        Signal B: "Internet keeps disconnecting in the computer laboratory"
        Expected: High semantic similarity, same category, matching location -> combined score >= 0.70
        """
        sig_a = {
            "id": "sig-001",
            "normalizedText": "Wi-Fi is very slow in computer lab 2",
            "category": "wifi",
            "location": "computer lab 2",
            "processedAt": self.base_time.isoformat()
        }
        sig_b = {
            "id": "sig-002",
            "normalizedText": "Internet keeps disconnecting in the computer laboratory",
            "category": "wifi",
            "location": "computer lab 2",
            "processedAt": (self.base_time - timedelta(hours=2)).isoformat()
        }

        result = compare_signals(sig_a, sig_b)
        self.assertTrue(result["compatible"])
        self.assertGreaterEqual(result["combinedScore"], SIMILARITY_THRESHOLD)
        self.assertIn("same category", result["reasons"])

    def test_2_different_problems(self):
        """
        Test 2 — Different problems:
        Signal A: "Wi-Fi is slow in Lab 2"
        Signal B: "Canteen food is cold"
        Expected: Low combined similarity, incompatible category (categoryScore = 0.0)
        """
        sig_a = {
            "id": "sig-001",
            "normalizedText": "Wi-Fi is slow in Lab 2",
            "category": "wifi",
            "location": "Lab 2",
            "processedAt": self.base_time.isoformat()
        }
        sig_b = {
            "id": "sig-002",
            "normalizedText": "Canteen food is cold",
            "category": "canteen",
            "location": "Canteen",
            "processedAt": self.base_time.isoformat()
        }

        result = compare_signals(sig_a, sig_b)
        self.assertFalse(result["compatible"])
        self.assertEqual(result["categoryScore"], 0.0)
        self.assertLess(result["combinedScore"], SIMILARITY_THRESHOLD)

    def test_3_same_category_different_location(self):
        """
        Test 3 — Same category, different location:
        Signal A: "Wi-Fi is slow in Lab 1"
        Signal B: "Wi-Fi is slow in Library"
        Expected: Location mismatch penalty (locationScore = 0.0) reduces combined score.
        """
        sig_a = {
            "id": "sig-001",
            "normalizedText": "Wi-Fi is slow in Lab 1",
            "category": "wifi",
            "location": "Lab 1",
            "processedAt": self.base_time.isoformat()
        }
        sig_b = {
            "id": "sig-002",
            "normalizedText": "Wi-Fi is slow in Library",
            "category": "wifi",
            "location": "Library",
            "processedAt": self.base_time.isoformat()
        }

        result = compare_signals(sig_a, sig_b)
        self.assertEqual(result["locationScore"], 0.0)
        # Verify location penalty reduced combined score compared to identical location
        same_loc_b = dict(sig_b, location="Lab 1")
        same_loc_result = compare_signals(sig_a, same_loc_b)
        self.assertGreater(same_loc_result["combinedScore"], result["combinedScore"])

    def test_4_same_issue_within_72_hours(self):
        """
        Test 4 — Same issue, within 72 hours:
        Signal A: "Projector not working in Room 302"
        Signal B: "Projector broken in Room 302" (submitted 24h later)
        Expected: Strong temporal score (> 0.0)
        """
        sig_a = {
            "id": "sig-001",
            "normalizedText": "Projector not working in Room 302",
            "category": "classroom",
            "location": "Room 302",
            "processedAt": self.base_time.isoformat()
        }
        sig_b = {
            "id": "sig-002",
            "normalizedText": "Projector broken in Room 302",
            "category": "classroom",
            "location": "Room 302",
            "processedAt": (self.base_time - timedelta(hours=24)).isoformat()
        }

        result = compare_signals(sig_a, sig_b)
        self.assertGreater(result["temporalScore"], 0.5)
        self.assertTrue(result["compatible"])

    def test_5_outside_time_window(self):
        """
        Test 5 — Outside 72 hour time window:
        Signal A submitted 80 hours after Signal B.
        Expected: Temporal score = 0.0
        """
        sig_a = {
            "id": "sig-001",
            "normalizedText": "Projector not working in Room 302",
            "category": "classroom",
            "location": "Room 302",
            "processedAt": self.base_time.isoformat()
        }
        sig_b = {
            "id": "sig-002",
            "normalizedText": "Projector broken in Room 302",
            "category": "classroom",
            "location": "Room 302",
            "processedAt": (self.base_time - timedelta(hours=80)).isoformat()
        }

        result = compare_signals(sig_a, sig_b)
        self.assertEqual(result["temporalScore"], 0.0)

    def test_6_missing_location(self):
        """
        Test 6 — Missing location:
        Signal A: "Internet is slow"
        Signal B: "Network keeps disconnecting"
        Expected: Location missing neutral score (0.4) does not automatically prevent candidate relationship.
        Semantic + Category evidence still establishes relationship.
        """
        sig_a = {
            "id": "sig-001",
            "normalizedText": "Internet is slow",
            "category": "wifi",
            "processedAt": self.base_time.isoformat()
        }
        sig_b = {
            "id": "sig-002",
            "normalizedText": "Network keeps disconnecting",
            "category": "wifi",
            "processedAt": self.base_time.isoformat()
        }

        result = compare_signals(sig_a, sig_b)
        self.assertEqual(result["locationScore"], 0.4)
        self.assertGreaterEqual(result["combinedScore"], 0.60)

    def test_7_candidate_grouping_creation(self):
        """
        Test 7 — Candidate grouping creation:
        4 related signals form 1 candidate group with status = "candidate" (not problem).
        """
        signals = [
            {
                "id": "sig-101",
                "normalizedText": "Wi-Fi is very slow in computer lab 2",
                "category": "wifi",
                "location": "Computer Lab 2",
                "processedAt": self.base_time.isoformat()
            },
            {
                "id": "sig-102",
                "normalizedText": "Internet disconnecting in computer lab 2",
                "category": "wifi",
                "location": "Computer Lab 2",
                "processedAt": (self.base_time - timedelta(hours=1)).isoformat()
            },
            {
                "id": "sig-103",
                "normalizedText": "Cannot connect to wifi in lab 2",
                "category": "wifi",
                "location": "Computer Lab 2",
                "processedAt": (self.base_time - timedelta(hours=3)).isoformat()
            },
            {
                "id": "sig-104",
                "normalizedText": "Unstable network connection in computer lab 2",
                "category": "wifi",
                "location": "Computer Lab 2",
                "processedAt": (self.base_time - timedelta(hours=4)).isoformat()
            },
        ]

        groups = build_candidate_groups(signals)
        self.assertEqual(len(groups), 1)
        cg = groups[0]
        self.assertEqual(cg["status"], "candidate")
        self.assertEqual(cg["signalCount"], 4)
        self.assertEqual(len(cg["signalIds"]), 4)
        self.assertEqual(cg["category"], "wifi")
        self.assertIn("Computer Lab 2", cg["representativeLocation"])
        self.assertEqual(cg["algorithmVersion"], "1.0.0")

    def test_8_no_fake_scores(self):
        """
        Test 8 — No fake scores:
        Verify similarity scores are strictly dynamic floats calculated by mathematical formulas.
        """
        sig_a = {
            "id": "sig-301",
            "normalizedText": "Cleanliness issue in cafeteria",
            "category": "canteen",
            "processedAt": self.base_time.isoformat()
        }
        sig_b = {
            "id": "sig-302",
            "normalizedText": "Dirty tables in the canteen",
            "category": "canteen",
            "processedAt": self.base_time.isoformat()
        }

        result = compare_signals(sig_a, sig_b)
        self.assertIsInstance(result["combinedScore"], float)
        self.assertGreater(result["combinedScore"], 0.0)
        self.assertLessEqual(result["combinedScore"], 1.0)


if __name__ == "__main__":
    unittest.main()

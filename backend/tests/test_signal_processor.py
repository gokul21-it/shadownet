"""
Unit tests for SHADOWNET Signal Processing Engine (Step 3).
"""

import unittest
from pydantic import ValidationError
from app.models.signal import SignalProcessingInput
from app.services.signal_processor import process_signal

class TestSignalProcessor(unittest.TestCase):

    def test_case_1_wifi_slow_in_computer_lab(self):
        """
        Test 1:
        Input: "Wi-Fi is very slow in computer lab 2"
        Expected: category = wifi, sentiment = negative, keywords include: wifi, slow, computer lab
        """
        input_data = SignalProcessingInput(
            id="sig-test-001",
            description="Wi-Fi is very slow in computer lab 2",
            category="wifi",
            location="Computer Lab 2",
            severity="medium"
        )
        result = process_signal(input_data)

        self.assertEqual(result.category, "wifi")
        self.assertEqual(result.sentiment, "negative")
        self.assertIn("wifi", result.keywords)
        self.assertIn("slow", result.keywords)
        self.assertIn("computer lab", result.keywords)

    def test_case_2_canteen_queue_long(self):
        """
        Test 2:
        Input: "Canteen queue is extremely long after lunch"
        Expected: sentiment = negative, keywords include: canteen, queue, lunch
        """
        input_data = SignalProcessingInput(
            id="sig-test-002",
            description="Canteen queue is extremely long after lunch",
            category="canteen",
            severity="medium"
        )
        result = process_signal(input_data)

        self.assertEqual(result.sentiment, "negative")
        self.assertIn("canteen", result.keywords)
        self.assertIn("queue", result.keywords)
        self.assertIn("lunch", result.keywords)

    def test_case_3_projector_working_well(self):
        """
        Test 3:
        Input: "Projector is working well today"
        Expected: sentiment = positive, keywords include: projector, working
        """
        input_data = SignalProcessingInput(
            id="sig-test-003",
            description="Projector is working well today",
            category="classroom",
            severity="low"
        )
        result = process_signal(input_data)

        self.assertEqual(result.sentiment, "positive")
        self.assertIn("projector", result.keywords)
        self.assertIn("working", result.keywords)

    def test_case_4_empty_message_validation_error(self):
        """
        Test 4:
        Input: "" (Empty string)
        Expected: Validation Error
        """
        with self.assertRaises(ValidationError):
            SignalProcessingInput(
                id="sig-test-004",
                description="",
                category="wifi",
                severity="low"
            )

    def test_case_5_invalid_category_validation_error(self):
        """
        Test 5:
        Invalid category: "invalid_category"
        Expected: Validation Error
        """
        with self.assertRaises(ValidationError):
            SignalProcessingInput(
                id="sig-test-005",
                description="Some valid description here",
                category="invalid_category",  # type: ignore
                severity="low"
            )


if __name__ == "__main__":
    unittest.main()

import unittest
from server import evaluate, validate_flag


class FlagTests(unittest.TestCase):
    def test_evaluation_is_stable(self):
        self.assertEqual(evaluate("recommendations", "ada"), evaluate("recommendations", "ada"))

    def test_disabled_flag_never_evaluates_true(self):
        self.assertFalse(evaluate("new-checkout", "ada")["enabled"])

    def test_evaluation_requires_a_user_identifier(self):
        with self.assertRaisesRegex(ValueError, "user_id is required"):
            evaluate("recommendations", "")

    def test_evaluation_rejects_blank_user_identifier(self):
        with self.assertRaisesRegex(ValueError, "user_id is required"):
            evaluate("recommendations", "   ")

    def test_evaluation_normalizes_user_identifier_whitespace(self):
        self.assertEqual(evaluate("recommendations", "ada"), evaluate("recommendations", " ada "))

    def test_flag_updates_discard_unknown_fields(self):
        self.assertEqual(
            validate_flag({"enabled": True, "rollout": 50, "owner": "experiments"}),
            {"enabled": True, "rollout": 50},
        )

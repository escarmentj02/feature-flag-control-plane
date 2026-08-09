import unittest
from server import evaluate


class FlagTests(unittest.TestCase):
    def test_evaluation_is_stable(self):
        self.assertEqual(evaluate("recommendations", "ada"), evaluate("recommendations", "ada"))

    def test_disabled_flag_never_evaluates_true(self):
        self.assertFalse(evaluate("new-checkout", "ada")["enabled"])

import unittest

from demos import intake_workflow as intake


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.box = intake.Intake()
        self.addCleanup(self.box.close)
        self.box.load(intake.MESSAGES)

    def test_repeat_runs_and_replies_add_nothing(self):
        self.assertEqual(self.box.load(intake.MESSAGES), 0)
        self.assertEqual(self.box.get(1)["value"], 650000)

    def test_unclear_values_are_missing_not_guessed(self):
        self.assertEqual(self.box.get(2)["status"], "Needs details")
        record, missing = intake.parse("Name: A\nTown: B\nTown: C\nYear built: 19845\nEstimated value: 5 or 6")
        self.assertEqual(missing, ["town", "year_built", "value"])
        self.assertEqual(intake.parse("Name:\nTown: B")[0]["name"], None)

    def test_only_defined_status_changes_are_recorded(self):
        with self.assertRaises(ValueError):
            self.box.move(1, "Responded", "Analyst")
        self.box.move(1, "In review", "Analyst")
        self.assertEqual(self.box.history(1), [("New", "In review", "Analyst")])

    def test_letter_needs_every_field(self):
        self.assertIn("R-0001", self.box.letter(1, "received"))
        self.assertIn("year built, value", self.box.letter(2, "details"))
        with self.assertRaises(ValueError):
            self.box.letter(1, "details")

import json
import unittest

from demos import document_agent as agent
from demos import evaluate_agent as evaluation


class EvaluationTests(unittest.TestCase):
    def score(self, answer):
        group = evaluation.cases()
        rows, _ = evaluation.evaluate(lambda case: agent.ScriptedModel([("answer", answer(case))] * 2), group)
        return evaluation.summarize(rows)

    def test_right_answers_score_full_marks_and_empty_answers_score_none(self):
        best, empty = self.score(evaluation.locate), self.score(lambda case: [])
        self.assertEqual((best["fields_correct"]["hits"], best["accepted_correctly"]["hits"]), (378, 36))
        self.assertEqual((best["problems_sent_to_review"]["hits"], best["wrongly_accepted"]["hits"]), (18, 0))
        self.assertEqual((empty["fields_correct"]["hits"], empty["accepted_correctly"]["hits"]), (0, 0))

    def test_saved_results_match_a_fresh_run(self):
        saved = json.loads(evaluation.RESULTS.read_text(encoding="utf-8"))
        rows, _ = evaluation.evaluate(lambda c: evaluation.label_rules(c["document"]), evaluation.cases())
        self.assertEqual(saved["rules"], json.loads(json.dumps(evaluation.summarize(rows))))
        self.assertEqual(saved["safeguards"], evaluation.safeguard_test(evaluation.cases()))

    def test_failed_requests_are_not_scored_as_wrong(self):
        rows, _ = evaluation.evaluate(lambda c: lambda m: agent.Reply("api_error"), evaluation.cases(per_kind=1))
        summary = evaluation.summarize(rows)
        self.assertEqual((summary["documents"], summary["failed_requests"]), (0, 9))

import json
import unittest
from types import SimpleNamespace

from demos import document_agent as agent
from demos import evaluate_agent as evaluation


class DocumentAgentTests(unittest.TestCase):
    def setUp(self):
        self.document = agent.DOCUMENTS["Certificate A"]
        self.good = agent.read_labels(self.document)

    def problems(self, fields):
        return " ".join(agent.validate(self.document.splitlines(), fields, agent.POLICIES))

    def change(self, name, **changes):
        return self.problems([{**f, **changes} if f["name"] == name else f for f in self.good])

    def play(self, *steps):
        return agent.run(agent.ScriptedModel(steps), self.document)

    def test_expected_outcomes(self):
        outcomes = [agent.run(agent.script(n), d)["outcome"] for n, d in agent.DOCUMENTS.items()]
        self.assertEqual(outcomes, ["Accepted", "Review", "Review"])

    def test_validation_catches_each_kind_of_error(self):
        self.assertEqual(self.problems(self.good), "")
        self.assertIn("quote is not on", self.change("reinsurer", quote="Reinsurer: Other Re"))
        self.assertIn("does not state", self.change("reinsurer", value="Other Re"))
        self.assertIn("approved list", self.change("reinsurer", value="Example"))
        self.assertIn("does not state", self.change("gross_premium", value="8000"))
        self.assertIn("does not state", self.change("policy", value="DEMO-P-20"))
        self.assertIn("does not state", self.change("effective", value="2031-01-03"))
        self.assertIn("quote is not on", self.change("effective", line=99))
        self.assertIn("not stated", self.change("reinsurer", value=None, quote=None, line=None))
        self.assertIn("not stated", self.problems(self.good[:-1]))
        self.assertIn("list of objects", self.problems("not a list"))

    def test_dates_are_read_in_every_format(self):
        for text in ("2031-03-01", "03/01/2031", "March 1, 2031", "1 March 2031"):
            self.assertEqual(agent.dates_in(f"from {text} on"), ["2031-03-01"])
        self.assertEqual(agent.dates_in("13/45/2031"), [])

    def test_disallowed_tool_never_runs_and_forces_review(self):
        result = self.play(("approve_payment", {}), ("answer", self.good))
        self.assertEqual(result["outcome"], "Review")
        self.assertIn("Refused", result["trace"][0]["result"])

    def test_model_that_never_answers_goes_to_review(self):
        self.assertEqual(self.play()["outcome"], "Review")
        endless = self.play(*[("search_document", {"query": "x"})] * 20)
        self.assertEqual((endless["outcome"], len(endless["trace"])), ("Review", agent.MAX_TURNS))

    def test_unusable_replies_are_never_used(self):
        text = json.dumps({"fields": self.good})
        for stop in ("max_tokens", "refusal", "api_error", "schema_enforcement_failed"):
            reply = agent.Reply(stop, calls=[("id", "lookup_policy", {"policy": "x"})], text=text)
            result = agent.run(lambda m: reply, self.document)
            self.assertEqual((result["outcome"], result["trace"]), ("Review", []))
        replies = iter([agent.Reply("schema_enforcement_failed"), agent.Reply("end_turn", text=text)])
        self.assertEqual(agent.run(lambda m: next(replies), self.document)["outcome"], "Accepted")
        self.assertEqual(agent.run(lambda m: agent.Reply("end_turn", text="{"), self.document)["outcome"], "Review")

    def test_live_adapter_sends_tools_and_schema_and_keeps_history_unchanged(self):
        sent = []
        search = SimpleNamespace(type="tool_use", id="1", name="search_document", input={"query": ""})
        answer = SimpleNamespace(type="text", text=json.dumps({"fields": self.good}))
        usage = SimpleNamespace(input_tokens=100, output_tokens=20, cache_creation_input_tokens=None,
                                cache_read_input_tokens=5)
        replies = iter([("tool_use", [SimpleNamespace(type="thinking"), search]), ("end_turn", [answer])])

        def create(**request):
            sent.append({**request, "messages": list(request["messages"])})
            stop, content = next(replies)
            return SimpleNamespace(stop_reason=stop, content=content, usage=usage, model=agent.MODEL)
        client = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(create=create)))
        result = agent.run(agent.ClaudeModel(client), self.document)
        self.assertEqual((result["outcome"], result["usage"]), ("Accepted", {"calls": 2, "input": 210, "output": 40}))
        self.assertTrue(all(t["strict"] for t in sent[0]["tools"]))
        self.assertEqual(sent[0]["output_config"]["format"]["schema"], agent.ANSWER_SCHEMA)
        self.assertEqual(sent[1]["messages"][:1], sent[0]["messages"])
        self.assertEqual(sent[1]["messages"][1]["content"][0].type, "thinking")
        self.assertEqual(sent[1]["messages"][2]["content"][0]["tool_use_id"], "1")

    def test_web_page_shows_the_real_run_and_results(self):
        saved = json.loads(evaluation.RESULTS.read_text(encoding="utf-8"))
        self.assertEqual(evaluation.PAGE_DATA.read_text(encoding="utf-8"), evaluation.page_data(saved))

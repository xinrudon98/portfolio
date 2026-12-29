import unittest
from collections import Counter

from demos.workload_balancer import assign


class WorkloadBalancerTests(unittest.TestCase):
    def test_moves_toward_targets(self):
        cases = [{"id": n} for n in range(8)]
        counts = Counter(assign(cases, {"a": 2}, {"a": 0.5, "b": 0.5}).values())
        self.assertEqual(counts, {"a": 3, "b": 5})

    def test_specialist_rule_wins(self):
        result = assign([{"id": 1, "special": True}], {"a": 9}, {"a": 0.5, "b": 0.5}, "a")
        self.assertEqual(result, {1: "a"})

    def test_rejects_bad_targets(self):
        with self.assertRaises(ValueError):
            assign([], {}, {"a": 0.4})

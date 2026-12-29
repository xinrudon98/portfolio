import random
import unittest
from decimal import Decimal
from itertools import combinations

from demos.exact_reconciliation import combinations_for, match_payments, reconcile


class ReconciliationTests(unittest.TestCase):
    def test_reversal_nets_to_exact_match(self):
        row = reconcile([("A", "0.30"), ("A", "-0.10")], [("A", "0.20")])[0]
        self.assertTrue(row["matched"])

    def test_one_cent_is_an_exception(self):
        row = reconcile([("A", "1.00")], [("A", "1.01")])[0]
        self.assertEqual((row["matched"], row["difference"]), (False, Decimal("0.01")))

    def test_reports_records_on_one_side(self):
        reasons = [r["reason"] for r in reconcile([("A", "1")], [("B", "1")])]
        self.assertEqual(reasons, ["Not found in payments", "Not found in bookings"])

    def test_combination_search_matches_brute_force(self):
        rng = random.Random(4)
        for _ in range(40):
            amounts = {f"I{i}": f"{rng.randrange(-300, 900) / 100:.2f}" for i in range(9)}
            target = Decimal(rng.randrange(0, 2000)) / 100
            expected = {names for size in range(1, 10) for names in combinations(sorted(amounts), size)
                        if sum(Decimal(amounts[n]) for n in names) == target}
            self.assertEqual({tuple(sorted(f)) for f in combinations_for(target, amounts, limit=9999)}, expected)

    def test_only_certain_payments_are_matched(self):
        result = match_payments({"P1": "30", "P2": "10", "P3": "99"}, {"A": "10", "B": "10", "C": "30.00"})
        self.assertEqual([r["status"] for r in result.values()], ["Matched", "Ambiguous", "No combination"])
        shared = match_payments({"P1": "10", "P2": "10"}, {"A": "10"})
        self.assertEqual({r["status"] for r in shared.values()}, {"Shared invoice"})

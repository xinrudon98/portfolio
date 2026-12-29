import random
import unittest
from itertools import combinations

from demos import form_combinations as forms


class FormCombinationTests(unittest.TestCase):
    def test_sets_and_count_match_brute_force(self):
        rng = random.Random(8)
        for _ in range(150):
            names = tuple("ABCDEFGH"[:rng.randint(2, 8)])

            def pair():
                return tuple(rng.sample(names, 2))

            rules = forms.Rules(names, frozenset(rng.sample(names, rng.randint(0, 1))),
                                tuple(pair() for _ in range(rng.randint(0, 3))),
                                dict(pair() for _ in range(rng.randint(0, 2))),
                                tuple(pair() for _ in range(rng.randint(0, 1))))
            expected = {c for n in range(len(names) + 1) for c in combinations(names, n)
                        if not forms.problems(c, rules)}
            found = list(forms.form_sets(rules))
            self.assertEqual(set(found), expected)
            self.assertEqual(len(found), len(expected))
            self.assertEqual(forms.count_form_sets(rules), len(expected))

    def test_large_total_is_counted_without_listing(self):
        names = tuple(range(60))
        rules = forms.Rules(names, conflicts=tuple((n, n + 1) for n in range(0, 60, 2)))
        self.assertEqual(forms.count_form_sets(rules), 3 ** 30)

    def test_each_broken_rule_is_explained_and_unknown_forms_are_refused(self):
        chosen = {"Cover page", "Plan A", "Plan B", "Pool rider", "Pool exclusion"}
        self.assertEqual(len(forms.problems(chosen, forms.DEMO)), 4)
        with self.assertRaises(ValueError):
            forms.Rules(("A",), conflicts=(("A", "B"),))

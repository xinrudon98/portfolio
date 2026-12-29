"""Build every valid set of document forms from explicit rules. Illustrative demo with invented forms.

  * form_sets: backtracking that abandons a branch as soon as two chosen forms conflict
  * count_form_sets: splits the forms into groups that no rule connects and multiplies the group
    counts, so a very large total is known without listing every set
"""
from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field, replace
from itertools import islice
from math import prod


@dataclass(frozen=True)
class Rules:
    forms: tuple                                    # print order
    required: frozenset = frozenset()
    conflicts: tuple = ()                           # pairs that cannot appear together
    needs: dict = field(default_factory=dict)       # form -> form it depends on
    choose_one: tuple = ()                          # groups with exactly one choice

    def __post_init__(self) -> None:
        named = set(self.required) | set(self.needs) | set(self.needs.values())
        named |= {f for group in self.conflicts + self.choose_one for f in group}
        if len(set(self.forms)) != len(self.forms) or named - set(self.forms):
            raise ValueError("Forms must be unique and every rule must use a listed form")


def problems(chosen: Iterable[str], rules: Rules) -> list[str]:
    """Every reason a set is invalid. An empty list means it is valid."""
    chosen = set(chosen)
    out = [f"{f} is required" for f in rules.forms if f in rules.required - chosen]
    out += [f"{a} conflicts with {b}" for a, b in rules.conflicts if {a, b} <= chosen]
    out += [f"{f} needs {other}" for f, other in rules.needs.items() if f in chosen and other not in chosen]
    out += ["Choose exactly one of " + ", ".join(g) for g in rules.choose_one if len(chosen & set(g)) != 1]
    return out


def form_sets(rules: Rules) -> Iterator[tuple[str, ...]]:
    """Yield each valid set once, always in print order."""
    blocked = {f: set() for f in rules.forms}
    for group in rules.choose_one + rules.conflicts:
        for f in group:
            blocked[f] |= set(group) - {f}

    def extend(position: int, chosen: tuple[str, ...]) -> Iterator[tuple[str, ...]]:
        if position == len(rules.forms):
            if not problems(chosen, rules):
                yield chosen
            return
        form = rules.forms[position]
        if form not in rules.required:
            yield from extend(position + 1, chosen)
        if not blocked[form] & set(chosen):
            yield from extend(position + 1, chosen + (form,))

    return extend(0, ())


def independent_groups(rules: Rules) -> list[set[str]]:
    """Forms linked by a rule stay together. All other choices are independent."""
    group = {f: {f} for f in rules.forms}
    for linked in rules.conflicts + rules.choose_one + tuple(rules.needs.items()):
        merged = set().union(*(group[f] for f in linked))
        for f in merged:
            group[f] = merged
    return list({id(g): g for g in group.values()}.values())


def count_form_sets(rules: Rules) -> int:
    def part(group: set[str]) -> Rules:
        return replace(rules, forms=tuple(f for f in rules.forms if f in group),
                       required=rules.required & group,
                       conflicts=tuple(c for c in rules.conflicts if set(c) <= group),
                       needs={f: n for f, n in rules.needs.items() if f in group},
                       choose_one=tuple(g for g in rules.choose_one if set(g) <= group))
    return prod(sum(1 for _ in form_sets(part(group))) for group in independent_groups(rules))


DEMO = Rules(forms=("Cover page", "Base terms", "Plan A", "Plan B", "Pool rider", "Pool exclusion",
                    "Fence notice", "Art schedule", "Travel rider", "Quiet hours"),
             required=frozenset({"Cover page", "Base terms"}),
             conflicts=(("Pool rider", "Pool exclusion"),),
             needs={"Pool rider": "Fence notice"},
             choose_one=(("Plan A", "Plan B"),))

if __name__ == "__main__":
    print(f"{2 ** len(DEMO.forms):,} possible selections, {count_form_sets(DEMO)} valid sets. The first three:")
    for chosen in islice(form_sets(DEMO), 3):
        print("  " + " + ".join(chosen))
    print("Why one set fails:", problems({"Cover page", "Plan A", "Plan B", "Pool rider"}, DEMO))
    large = Rules(forms=tuple(f"F{n}" for n in range(60)),
                  conflicts=tuple((f"F{n}", f"F{n + 1}") for n in range(0, 60, 2)))
    print(f"60 forms with 30 conflicts: {count_form_sets(large):,} valid sets, counted without listing them")

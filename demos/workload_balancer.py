"""Assign cases so that workloads move toward target shares. Synthetic example."""
from __future__ import annotations


def assign(cases: list[dict], workload: dict[str, int], targets: dict[str, float],
           specialist: str | None = None) -> dict:
    """Return {case_id: person}. Specialist cases are placed before the rest."""
    if abs(sum(targets.values()) - 1) > 1e-9:
        raise ValueError("Target shares must add up to 1")
    if specialist is not None and specialist not in targets:
        raise ValueError("The specialist must have a target share")
    load = {person: workload.get(person, 0) for person in targets}
    total = sum(load.values()) + len(cases)
    goal = {person: total * share for person, share in targets.items()}
    result = {}

    for case in sorted(cases, key=lambda c: not c.get("special", False)):
        if case.get("special") and specialist:
            person = specialist
        else:
            # Pick the person furthest below their goal; names break ties.
            person = min(sorted(load), key=lambda p: load[p] - goal[p])
        result[case["id"]] = person
        load[person] += 1
    return result


if __name__ == "__main__":
    demo = [{"id": "A"}, {"id": "B", "special": True}, {"id": "C"}, {"id": "D"}]
    print(assign(demo, {"Ana": 1, "Ben": 3}, {"Ana": 0.5, "Ben": 0.5}, specialist="Ben"))

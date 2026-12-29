"""Reconcile booked and paid amounts to the exact cent. Synthetic example.

  * reconcile: totals by reference, with a reason for every exception
  * match_payments: finds which invoices a combined payment covers when it has no reference
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterable
from decimal import Decimal


def total_by_reference(rows: Iterable[tuple[str, str]]) -> dict[str, Decimal]:
    totals = defaultdict(Decimal)
    for reference, amount in rows:
        totals[reference] += Decimal(amount)  # pass amounts as text, not floats
    return totals


def reconcile(booked: Iterable[tuple[str, str]], paid: Iterable[tuple[str, str]]) -> list[dict]:
    """Return one result per reference, including records found on one side only."""
    left, right = total_by_reference(booked), total_by_reference(paid)
    results = []
    for reference in sorted(left.keys() | right.keys()):
        difference = right.get(reference, Decimal(0)) - left.get(reference, Decimal(0))
        if reference not in right:
            reason = "Not found in payments"
        elif reference not in left:
            reason = "Not found in bookings"
        elif difference:
            reason = "Amount differs"
        else:
            reason = "Exact match"
        results.append({"reference": reference, "difference": difference,
                        "matched": reason == "Exact match", "reason": reason})
    return results


def combinations_for(target: str, amounts: dict[str, str], limit: int = 2) -> list[tuple[str, ...]]:
    """Up to `limit` sets of invoices that add up to the target, in exact cents.

    Meet in the middle: list the sums of each half, then look up what the other half
    must supply. That is about 2 x 2**(n/2) sums instead of 2**n.
    """
    if len(amounts) > 36:
        raise ValueError("Split the invoices into smaller groups first")
    items = [(name, int((Decimal(a) * 100).to_integral_exact())) for name, a in sorted(amounts.items())]
    goal = int((Decimal(target) * 100).to_integral_exact())

    def sums(part: list[tuple[str, int]]) -> list[tuple[int, tuple[str, ...]]]:
        out = [(0, ())]
        for name, cents in part:
            out += [(total + cents, names + (name,)) for total, names in out]
        return out

    right = sorted(sums(items[len(items) // 2:]))
    keys, found = [total for total, _ in right], []
    for total, names in sums(items[:len(items) // 2]):
        need = goal - total
        for k in range(bisect_left(keys, need), bisect_right(keys, need)):
            if names or right[k][1]:
                found.append(names + right[k][1])
                if len(found) == limit:
                    return found
    return found


def match_payments(payments: dict[str, str], invoices: dict[str, str]) -> dict[str, dict]:
    """Match a payment only when one combination fits. Ambiguous payments are left for a person."""
    open_invoices, result = dict(invoices), {}
    while True:
        waiting = [p for p in payments if p not in result]
        options = {p: combinations_for(payments[p], open_invoices) for p in waiting}
        certain = {p: found[0] for p, found in options.items() if len(found) == 1}
        claims = Counter(name for names in certain.values() for name in names)
        settled = {p: names for p, names in certain.items() if all(claims[n] == 1 for n in names)}
        if not settled:
            for p in waiting:
                reason = "No combination" if not options[p] else "Shared invoice" if p in certain else "Ambiguous"
                result[p] = {"status": reason, "invoices": ()}
            return result
        for p, names in settled.items():
            result[p] = {"status": "Matched", "invoices": names}
            for name in names:
                del open_invoices[name]


if __name__ == "__main__":
    for row in reconcile([("R1", "10.10"), ("R1", "-0.10"), ("R2", "5.00")],
                         [("R1", "10.00"), ("R3", "2.00")]):
        print(row)
    invoices = {"I1": "120.10", "I2": "79.90", "I3": "55.25", "I4": "44.75", "I5": "100.00", "I6": "310.40"}
    for payment, match in match_payments({"P1": "365.65", "P2": "100.00", "P3": "12.00"}, invoices).items():
        print(payment, match)

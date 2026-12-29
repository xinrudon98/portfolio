"""Spatial index and decision engine. Illustrative demo with invented limits and data.

Two ways to index space:
  * hexagon rings, as used by H3, for neighbor searches
  * Hilbert-curve cells, the idea behind S2, for fast area queries on sorted IDs
This is a small teaching version, not the H3 or S2 library.
"""
from __future__ import annotations

import random
import threading
from bisect import bisect_left
from collections import defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from statistics import median


# ---------------------------------------------------------------- spatial index

def hex_disk(cell: tuple[int, int], rings: int) -> list[tuple[int, int]]:
    """Every hexagon within a number of rings, in axial (q, r) coordinates."""
    q, r = cell
    return [(q + dq, r + dr) for dq in range(-rings, rings + 1)
            for dr in range(max(-rings, -dq - rings), min(rings, -dq + rings) + 1)]


def curve_id(x: int, y: int, level: int) -> int:
    """Position of grid square (x, y) along a Hilbert curve with 4**level squares."""
    index, side = 0, 1 << (level - 1)
    while side:
        rx, ry = int(bool(x & side)), int(bool(y & side))
        index += side * side * ((3 * rx) ^ ry)
        if not ry:
            if rx:
                x, y = side - 1 - (x & (side - 1)), side - 1 - (y & (side - 1))
            x, y = y, x
        x, y = x & (side - 1), y & (side - 1)
        side >>= 1
    return index


def cover(box: tuple[int, int, int, int], level: int) -> list[tuple[int, int]]:
    """ID ranges [start, end) that exactly cover a box of squares, splitting only where needed."""
    x0, y0, x1, y1 = box
    ranges, stack = [], [(0, 0, level)]
    while stack:
        cx, cy, up = stack.pop()  # one square that is 2**up squares wide
        left, low = cx << up, cy << up
        right, top = left + (1 << up) - 1, low + (1 << up) - 1
        if right < x0 or left > x1 or top < y0 or low > y1:
            continue
        if x0 <= left and right <= x1 and y0 <= low and top <= y1:
            start = curve_id(cx, cy, level - up) << (2 * up) if up < level else 0
            ranges.append((start, start + (1 << 2 * up)))
        else:
            stack += [(cx * 2 + i, cy * 2 + j, up - 1) for i in (0, 1) for j in (0, 1)]
    merged = []
    for start, end in sorted(ranges):
        if merged and merged[-1][1] == start:
            merged[-1] = (merged[-1][0], end)
        else:
            merged.append((start, end))
    return merged


class CurveIndex:
    """Points sorted by curve ID, so an area query becomes a few binary searches."""

    def __init__(self, points: Iterable[tuple[int, int]], level: int = 10) -> None:
        self.level = level
        self.rows = sorted((curve_id(x, y, level), x, y) for x, y in points)
        self.keys = [row[0] for row in self.rows]

    def query(self, box: tuple[int, int, int, int]) -> list[tuple[int, int]]:
        return [(x, y) for start, end in cover(box, self.level)
                for _, x, y in self.rows[bisect_left(self.keys, start):bisect_left(self.keys, end)]]


def suggested_rate(quotes: dict, cell, minimum: int = 5, max_rings: int = 3, disk: Callable = hex_disk) -> dict:
    """Median of nearby quotes, widening one ring at a time until there is enough evidence.

    Pass disk=h3.grid_disk to run the same search on real H3 cells.
    """
    for rings in range(max_rings + 1):
        found = [rate for c in disk(cell, rings) for rate in quotes.get(c, ())]
        if len(found) >= minimum:
            return {"rate": median(found), "rings": rings, "quotes": len(found)}
    return {"rate": None, "rings": max_rings, "quotes": len(found)}


# ---------------------------------------------------------------- decision engine

@dataclass(frozen=True)
class Submission:
    id: str
    cell: tuple
    units: int
    replaces: str = ""
    location_confirmed: bool = True


class DecisionEngine:
    """Evaluates a submission without side effects; commits it safely under concurrent requests."""

    def __init__(self, max_units: int = 80, max_policies: int = 9) -> None:
        self.max_units, self.max_policies = max_units, max_policies
        self.policies, self.cells, self.committed = {}, defaultdict(set), {}
        self.lock = threading.Lock()

    def evaluate(self, s: Submission) -> dict:
        if s.units <= 0:
            raise ValueError("Units must be positive")
        if not s.location_confirmed:
            return {"decision": "REVIEW", "trace": [("location", "not confirmed", False)]}
        old = self.policies.get(s.replaces)
        if s.replaces and (old is None or old[0] != s.cell):
            return {"decision": "REVIEW", "trace": [("renewal", "replaced policy not found in this cell", False)]}
        kept = self.cells.get(s.cell, set()) - {s.replaces}  # a replaced policy is removed exactly once
        units, count = sum(self.policies[p][1] for p in kept) + s.units, len(kept) + 1
        trace = [("exposure", f"{units} of {self.max_units}", units <= self.max_units),
                 ("policies", f"{count} of {self.max_policies}", count <= self.max_policies)]
        return {"decision": "PASS" if all(ok for *_, ok in trace) else "DECLINE", "trace": trace}

    def commit(self, s: Submission) -> dict:
        """Check and reserve in one step. Sending the same request again returns the first result."""
        with self.lock:
            if s.id in self.committed:
                before, result = self.committed[s.id]
                if before != s:
                    raise ValueError("This request ID was already used for different data")
                return result
            result = self.evaluate(s)
            if result["decision"] == "PASS":
                if s.replaces:
                    self.cells[s.cell].discard(s.replaces)
                    del self.policies[s.replaces]
                self.policies[s.id] = (s.cell, s.units)
                self.cells[s.cell].add(s.id)
            self.committed[s.id] = (s, result)
            return result


def main() -> None:
    rng = random.Random(1)
    points = [(rng.randrange(1024), rng.randrange(1024)) for _ in range(50_000)]
    index, box = CurveIndex(points), (300, 300, 363, 379)
    found = index.query(box)
    print(f"Area query: {len(found)} of {len(points):,} points using {len(cover(box, 10))} ID ranges")

    engine = DecisionEngine()
    requests = [Submission(f"R{i}", (0, 0), 15) for i in range(40)]
    threads = [threading.Thread(target=engine.commit, args=(r,)) for r in requests]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    used = sum(units for _, units in engine.policies.values())
    print(f"40 requests at once: {len(engine.policies)} accepted, {used} of {engine.max_units} units used")
    print("Rate evidence:", suggested_rate({(0, 0): [1.1, 1.2], (1, 0): [1.3, 1.0], (0, 2): [1.6]}, (0, 0)))


if __name__ == "__main__":
    main()

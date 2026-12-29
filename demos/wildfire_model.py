"""Wildfire accumulation: BallTree search, DBSCAN clusters and Monte Carlo loss.

Illustrative demo: the locations (in open ocean), values and settings are invented.
The algorithms are written out here to show how they work. The tests compare them
with brute force, and with scikit-learn when it is installed.
"""
from __future__ import annotations

import math
import random

Point = tuple[float, float]  # latitude and longitude in degrees

EARTH_KM = 6371.0088


def haversine(a: Point, b: Point) -> float:
    """Great-circle distance in km between two (latitude, longitude) points in degrees."""
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_KM * math.asin(min(1, math.sqrt(h)))


class BallTree:
    """Nested balls of points. A search skips a ball that is out of reach and takes one that is fully inside."""

    def __init__(self, points: list[Point], leaf_size: int = 12) -> None:
        self.points, self.leaf_size, self.checks = points, leaf_size, 0
        self.root = self._build(list(range(len(points)))) if points else None

    @staticmethod
    def _unit(point: Point) -> tuple[float, float, float]:
        lat, lon = map(math.radians, point)
        return math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)

    def _build(self, ids: list[int]) -> dict:
        axes = list(zip(*(self._unit(self.points[i]) for i in ids)))
        x, y, z = (sum(axis) / len(ids) for axis in axes)
        center = math.degrees(math.atan2(z, math.hypot(x, y))), math.degrees(math.atan2(y, x))
        ball = {"center": center, "radius": max(haversine(center, self.points[i]) for i in ids), "ids": ids}
        if len(ids) > self.leaf_size:
            widest = max(axes, key=lambda axis: max(axis) - min(axis))
            order = [i for _, i in sorted(zip(widest, ids))]
            ball["parts"] = [self._build(order[:len(ids) // 2]), self._build(order[len(ids) // 2:])]
        return ball

    def within(self, point: Point, km: float) -> list[int]:
        """Indexes of every point within km, in ascending order."""
        found, stack = [], [self.root] if self.root else []
        while stack:
            ball = stack.pop()
            distance = haversine(point, ball["center"])
            self.checks += 1
            if distance - ball["radius"] > km + 1e-9:
                continue
            if distance + ball["radius"] <= km - 1e-9:
                found += ball["ids"]
            elif "parts" in ball:
                stack += ball["parts"]
            else:
                self.checks += len(ball["ids"])
                found += [i for i in ball["ids"] if haversine(point, self.points[i]) <= km]
        return sorted(found)


def dbscan(tree: BallTree, km: float, min_points: int) -> list[int]:
    """Density clusters. Returns a label for each point; -1 means it belongs to no cluster."""
    near = [tree.within(p, km) for p in tree.points]
    labels, cluster = [-1] * len(near), 0
    for start in range(len(near)):
        if labels[start] != -1 or len(near[start]) < min_points:
            continue
        labels[start], frontier = cluster, [start]
        while frontier:
            for j in near[frontier.pop()]:
                if labels[j] == -1:
                    labels[j] = cluster
                    if len(near[j]) >= min_points:  # only dense points extend the cluster
                        frontier.append(j)
        cluster += 1
    return labels


def simulate(tree: BallTree, values: list[float], reach: float = 6.0, strength: float = 0.6,
             events: int = 2000, seed: int = 1) -> list[float]:
    """Monte Carlo: share of total value lost in each event, sorted from smallest to largest."""
    links = [[(j, strength * math.exp(-2 * haversine(p, tree.points[j]) / reach))
              for j in tree.within(p, reach) if j != i] for i, p in enumerate(tree.points)]
    rng, total, losses = random.Random(seed), sum(values), []
    for _ in range(events):
        start = rng.randrange(len(links))
        burned, frontier = {start}, [start]
        while frontier:
            for j, chance in links[frontier.pop()]:
                if j not in burned and rng.random() < chance:
                    burned.add(j)
                    frontier.append(j)
        losses.append(sum(values[i] for i in burned) / total)
    return sorted(losses)


def tail(losses: list[float], level: float = 0.99) -> dict[str, float]:
    """Loss at the level, a 95% interval for it, and the average loss from there up."""
    n = len(losses)
    middle, spread = n * level, 1.96 * math.sqrt(n * level * (1 - level))

    def at(position: float) -> float:
        return losses[min(n - 1, max(0, math.ceil(position) - 1))]

    beyond = losses[math.ceil(middle) - 1:]
    return {"loss": at(middle), "low": at(middle - spread), "high": at(middle + spread),
            "beyond": sum(beyond) / len(beyond)}


def portfolio(clustered: bool, count: int = 300, seed: int = 5) -> tuple[list[Point], list[float]]:
    """Invented (latitude, longitude) points and insured values."""
    rng = random.Random(seed)
    centers = [(0.25, -150.75), (0.3, -150.25), (0.75, -150.5)]
    points = [(rng.gauss(centers[i % 3][0], 0.07), rng.gauss(centers[i % 3][1], 0.07)) if clustered
              else (rng.uniform(0, 1), rng.uniform(-151, -150)) for i in range(count)]
    return points, [rng.uniform(1, 5) for _ in points]


def main() -> None:
    for name, clustered in (("Clustered", True), ("Spread out", False)):
        points, values = portfolio(clustered)
        tree = BallTree(points)
        labels = dbscan(tree, km=4, min_points=8)
        checks, clusters = tree.checks, max(labels) + 1
        totals = [sum(v for v, c in zip(values, labels) if c == k) for k in range(clusters)]
        share = max(totals, default=0) / sum(values)
        t = tail(simulate(tree, values))
        print(f"{name}: {clusters} clusters, largest holds {share:.0%} of value; {checks:,} distance checks "
              f"instead of {len(points) ** 2:,}")
        print(f"  1-in-100 loss {t['loss']:.1%} (95% interval {t['low']:.1%} to {t['high']:.1%}), "
              f"average beyond {t['beyond']:.1%}")


if __name__ == "__main__":
    main()

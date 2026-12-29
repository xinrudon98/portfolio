import random
import threading
import unittest

from demos import spatial_engine as spatial
from tests.helpers import needs


class SpatialEngineTests(unittest.TestCase):
    def test_curve_visits_every_square_once_and_never_jumps(self):
        order = {spatial.curve_id(x, y, 5): (x, y) for x in range(32) for y in range(32)}
        self.assertEqual(sorted(order), list(range(1024)))
        for i in range(1023):
            (a, b), (c, d) = order[i], order[i + 1]
            self.assertEqual(abs(a - c) + abs(b - d), 1)

    def test_area_query_matches_brute_force(self):
        rng = random.Random(8)
        points = [(rng.randrange(256), rng.randrange(256)) for _ in range(3000)]
        index = spatial.CurveIndex(points, level=8)
        for _ in range(60):
            x0, x1 = sorted((rng.randrange(256), rng.randrange(256)))
            y0, y1 = sorted((rng.randrange(256), rng.randrange(256)))
            expected = sorted(p for p in points if x0 <= p[0] <= x1 and y0 <= p[1] <= y1)
            self.assertEqual(sorted(index.query((x0, y0, x1, y1))), expected)

    def test_rate_search_widens_only_when_needed(self):
        self.assertEqual([len(set(spatial.hex_disk((2, -1), k))) for k in range(4)], [1, 7, 19, 37])
        self.assertEqual(spatial.suggested_rate({(0, 0): [1] * 5, (1, 0): [9]}, (0, 0))["rings"], 0)
        self.assertEqual(spatial.suggested_rate({(0, 0): [1], (2, 0): [3] * 4}, (0, 0))["rings"], 2)
        self.assertIsNone(spatial.suggested_rate({(9, 9): [1] * 9}, (0, 0))["rate"])

    def test_limits_hold_under_concurrent_requests(self):
        engine = spatial.DecisionEngine(max_units=100, max_policies=99)
        requests = [spatial.Submission(f"R{i}", (0, 0), 7) for i in range(200)]
        threads = [threading.Thread(target=engine.commit, args=(r,)) for r in requests]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sum(u for _, u in engine.policies.values()), 98)

    def test_renewal_is_counted_once_and_retries_are_safe(self):
        engine = spatial.DecisionEngine(max_units=80)
        engine.commit(spatial.Submission("old", (0, 0), 60))
        renewal = spatial.Submission("new", (0, 0), 75, replaces="old")
        first = engine.commit(renewal)
        self.assertEqual((first["decision"], engine.commit(renewal)), ("PASS", first))
        self.assertEqual(list(engine.policies), ["new"])
        again = engine.commit(spatial.Submission("new2", (0, 0), 5, replaces="old"))
        self.assertEqual(again["decision"], "REVIEW")
        with self.assertRaises(ValueError):
            engine.commit(spatial.Submission("new", (0, 0), 1))

    @needs("h3")
    def test_ring_search_on_real_h3_cells(self):
        import h3
        cell = h3.latlng_to_cell(0.0, -150.0, 8)  # open ocean
        for rings in range(4):
            self.assertEqual(len(spatial.hex_disk((0, 0), rings)), len(h3.grid_disk(cell, rings)))
        quotes = {cell: [1.0], h3.grid_ring(cell, 2)[0]: [3.0] * 4}
        found = spatial.suggested_rate(quotes, cell, disk=h3.grid_disk)
        self.assertEqual((found["rings"], found["quotes"], found["rate"]), (2, 5, 3.0))

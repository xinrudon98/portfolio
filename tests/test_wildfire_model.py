import random
import unittest

from demos import wildfire_model as wildfire
from tests.helpers import needs


class WildfireModelTests(unittest.TestCase):
    def setUp(self):
        self.points, self.values = wildfire.portfolio(clustered=True)
        self.tree = wildfire.BallTree(self.points)

    def test_ball_tree_matches_brute_force_with_fewer_checks(self):
        world = random.Random(2)
        anywhere = [(world.uniform(-90, 90), world.uniform(-180, 180)) for _ in range(300)]
        for points, km in ((self.points, 4), (anywhere, 2500), (anywhere, 15000)):
            tree = wildfire.BallTree(points)
            for p in points:
                expected = [j for j, q in enumerate(points) if wildfire.haversine(p, q) <= km]
                self.assertEqual(tree.within(p, km), expected)
        self.tree.checks = 0
        [self.tree.within(p, 4) for p in self.points]
        self.assertLess(self.tree.checks, len(self.points) ** 2 / 2)

    def test_dbscan_finds_the_three_groups_and_no_group_in_spread_out_points(self):
        self.assertEqual(max(wildfire.dbscan(self.tree, 4, 8)) + 1, 3)
        spread = wildfire.BallTree(wildfire.portfolio(clustered=False)[0])
        self.assertEqual(set(wildfire.dbscan(spread, 4, 8)), {-1})

    @needs("sklearn", "numpy")
    def test_tree_and_clusters_match_scikit_learn(self):
        import numpy as np
        from sklearn.cluster import DBSCAN
        from sklearn.neighbors import BallTree
        radians = np.radians(self.points)
        theirs = BallTree(radians, metric="haversine").query_radius(radians, 4 / wildfire.EARTH_KM)
        self.assertEqual([self.tree.within(p, 4) for p in self.points], [sorted(t.tolist()) for t in theirs])
        labels = DBSCAN(eps=4 / wildfire.EARTH_KM, min_samples=8, metric="haversine").fit(radians).labels_
        self.assertEqual(wildfire.dbscan(self.tree, 4, 8), labels.tolist())

    def test_simulation_is_repeatable_and_has_correct_limits(self):
        run = lambda **kw: wildfire.simulate(self.tree, self.values, events=100, **kw)
        self.assertEqual(run(), run())
        self.assertLessEqual(max(run(strength=0)), max(self.values) / sum(self.values))

    def test_clustering_raises_the_extreme_loss(self):
        points, values = wildfire.portfolio(clustered=False)
        spread = wildfire.tail(wildfire.simulate(wildfire.BallTree(points), values))
        clustered = wildfire.tail(wildfire.simulate(self.tree, self.values))
        self.assertGreater(clustered["low"], spread["high"])

import math
import unittest

from demos import risk_models as risk
from tests.helpers import needs


class RiskModelTests(unittest.TestCase):
    def test_both_models_recover_known_effects(self):
        rows, target = risk.pricing_data(4000)
        for true, ols, glm in list(zip(risk.TRUE_EFFECTS, risk.least_squares(rows, [math.log(y) for y in target]),
                                       risk.gamma_glm(rows, target)))[1:]:
            self.assertAlmostEqual(ols, true, delta=0.05)
            self.assertAlmostEqual(glm, true, delta=0.05)
        with self.assertRaises(ValueError):
            risk.least_squares([[1, 1], [1, 1]], [1, 2])
        with self.assertRaises(ValueError):
            risk.gamma_glm([[1.0], [1.0]], [1.0, 0.0])

    def test_gamma_glm_removes_the_bias_in_total_premium(self):
        error = risk.compare_models()
        self.assertLess(error["OLS on log premium"], -0.08)
        self.assertLess(abs(error["Gamma GLM"]), 0.03)

    @needs("statsmodels", "numpy")
    def test_models_match_statsmodels(self):
        import statsmodels.api as sm
        rows, target = risk.pricing_data(1500)
        logs = [math.log(y) for y in target]
        theirs = sm.GLM(target, rows, family=sm.families.Gamma(link=sm.families.links.Log())).fit()
        for a, b in zip([*risk.least_squares(rows, logs), *risk.gamma_glm(rows, target)],
                        [*sm.OLS(logs, rows).fit().params, *theirs.params]):
            self.assertAlmostEqual(a, b, places=6)

    def test_credibility_limits(self):
        self.assertEqual(risk.credibility(0, 0, 0.7, 30), 0.7)
        self.assertAlmostEqual(risk.credibility(30, 30, 0.5, 30), 0.75)
        self.assertGreater(risk.credibility(900, 1000, 0.5, 30), 0.88)

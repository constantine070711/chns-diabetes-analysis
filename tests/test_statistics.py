"""Numerical checks against independent, established statistical libraries.

Run from the repository root after installing requirements-validation.txt:
    python -m unittest discover -s tests -v
"""

from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score, roc_curve
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from run_analysis import (
    auc_score, chi2_survival, fit_logit, normal_two_sided_p,
    rank_sum_test, roc_points, t_survival, welch_ttest,
)


class StatisticalReferenceTests(unittest.TestCase):
    def test_logistic_coefficients_and_standard_errors(self):
        rng = np.random.RandomState(74)
        x = pd.DataFrame(rng.normal(size=(400, 3)), columns=["x1", "x2", "x3"])
        eta = -0.6 + x.to_numpy() @ np.array([0.7, -0.4, 0.2])
        y = pd.Series(rng.binomial(1, 1.0 / (1.0 + np.exp(-eta))))
        actual = fit_logit(x, y)
        reference = sm.Logit(y, sm.add_constant(x)).fit(disp=False)
        self.assertTrue(actual["converged"])
        np.testing.assert_allclose(actual["beta"], reference.params, rtol=1e-8, atol=1e-9)
        np.testing.assert_allclose(actual["se"], reference.bse, rtol=1e-8, atol=1e-9)
        np.testing.assert_allclose(actual["predicted"], reference.predict(), rtol=1e-8, atol=1e-9)

    def test_singular_logistic_design_is_rejected(self):
        x = pd.DataFrame({"x1": [0, 1, 2, 3], "x2": [0, 2, 4, 6]})
        with self.assertRaisesRegex(ValueError, "singular"):
            fit_logit(x, pd.Series([0, 1, 0, 1]))

    def test_auc_and_roc_with_tied_scores(self):
        y = np.array([0, 1, 1, 0, 1, 0, 0, 1])
        scores = np.array([0.2, 0.2, 0.7, 0.7, 0.7, 0.1, 0.9, 0.9])
        for order in [np.arange(len(y)), np.arange(len(y))[::-1]]:
            yy, ss = y[order], scores[order]
            self.assertAlmostEqual(auc_score(yy, ss), roc_auc_score(yy, ss), places=14)
            actual = roc_points(yy, ss)
            reference = roc_curve(yy, ss, drop_intermediate=False)
            for a, b in zip(actual, reference):
                np.testing.assert_allclose(a, b, rtol=0, atol=1e-14)

    def test_auc_all_scores_tied_and_invalid_inputs(self):
        y = np.array([0, 1, 0, 1])
        self.assertEqual(auc_score(y, np.ones(4)), 0.5)
        fpr, tpr, _ = roc_points(y, np.ones(4))
        np.testing.assert_array_equal(fpr, [0.0, 1.0])
        np.testing.assert_array_equal(tpr, [0.0, 1.0])
        for invalid_y, invalid_scores in [([1, 1], [0.2, 0.3]), ([0, 1], [0.2, np.nan])]:
            with self.assertRaises(ValueError):
                auc_score(invalid_y, invalid_scores)

    def test_distribution_tail_probabilities(self):
        for df in [1, 2, 8, 30, 100]:
            for value in [0, 0.1, 1, 3, 10, 40]:
                with self.subTest(df=df, value=value):
                    self.assertAlmostEqual(t_survival(value, df), stats.t.sf(value, df), places=11)
                    self.assertAlmostEqual(chi2_survival(value, df), stats.chi2.sf(value, df), places=11)
        for value in [-8, -2, 0, 2, 8]:
            self.assertAlmostEqual(normal_two_sided_p(value), 2 * stats.norm.sf(abs(value)), places=14)

    def test_welch_and_rank_sum_with_missing_and_tied_values(self):
        a = pd.Series([0.5, 1, 1, 2, 3, 3, 6, np.nan])
        b = pd.Series([1, 2, 2, 3, 3, 4, 5, 8])
        self.assertAlmostEqual(
            welch_ttest(a, b), stats.ttest_ind(a.dropna(), b, equal_var=False).pvalue, places=12
        )
        reference = stats.mannwhitneyu(
            a.dropna(), b, alternative="two-sided", method="asymptotic", use_continuity=False
        )
        self.assertAlmostEqual(rank_sum_test(a, b), reference.pvalue, places=12)


if __name__ == "__main__":
    unittest.main()

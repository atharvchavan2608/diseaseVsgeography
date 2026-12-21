import unittest
import numpy as np
import pandas as pd
from decompose import decompose, stats


class DecompositionTest(unittest.TestCase):
    def panel(self, positivity):
        rng = np.random.default_rng(1)
        rows = []
        for u in range(20):
            for i, y in enumerate(range(2018, 2023)):
                s = float(rng.integers(100, 5000))
                rows.append(dict(unit=f'u{u}', year=y, samples=s, positives=s * positivity(u, i)))
        return pd.DataFrame(rows)

    def test_constant_positivity_means_counts_follow_samples(self):
        d = decompose(self.panel(lambda u, i: .2), range(2018, 2023))
        s = stats(d)
        self.assertEqual(s['n'], 80)
        self.assertAlmostEqual(s['slope_dP_on_dT'], 1.0)
        self.assertAlmostEqual(s['share_positivity'], 0.0)
        np.testing.assert_allclose(d.dP, d.dT + d.dR)

    def test_positivity_only_change_is_detected(self):
        p = self.panel(lambda u, i: .1 * (1 + i))
        p['samples'] = 1000.0
        p['positives'] = p.samples * .1 * (1 + p.groupby('unit').cumcount())
        s = stats(decompose(p, range(2018, 2023)))
        self.assertAlmostEqual(s['share_samples'], 0.0)
        self.assertAlmostEqual(s['share_positivity'], 1.0)


if __name__ == '__main__':
    unittest.main()

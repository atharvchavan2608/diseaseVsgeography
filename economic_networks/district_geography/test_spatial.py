import unittest
import numpy as np
from run_spatial import moran, holm


class SpatialTest(unittest.TestCase):
    def test_moran_on_path_graph(self):
        n = 10
        W = np.zeros((n, n))
        for i in range(n - 1):
            W[i, i + 1] = W[i + 1, i] = 1
        W = W / W.sum(1, keepdims=True)
        self.assertGreater(moran(np.arange(n, dtype=float), W), .7)      # smooth trend clusters
        self.assertLess(moran(np.array([1., -1] * 5), W), -.9)           # alternating pattern disperses
        x = np.random.default_rng(0).normal(size=n)
        self.assertAlmostEqual(moran(x, W), moran(3 * x + 5, W))          # location/scale invariant

    def test_holm(self):
        np.testing.assert_allclose(holm(np.array([.01, .04, .03])), [.03, .06, .06])


if __name__ == '__main__':
    unittest.main()

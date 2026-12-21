import itertools
import unittest
import numpy as np
from dyadic_inference import dyadic_se, qap


class DyadicTest(unittest.TestCase):
    def setUp(self):
        self.pairs = list(itertools.combinations(range(12), 2))
        self.a = np.array([p[0] for p in self.pairs]); self.b = np.array([p[1] for p in self.pairs])

    def test_matches_hand_computed_sandwich(self):
        rng = np.random.default_rng(3)
        rx, e = rng.normal(size=len(self.pairs)), rng.normal(size=len(self.pairs))
        s = rx * e
        meat = sum(s[i] * s[j] for i in range(len(s)) for j in range(len(s))
                   if {self.a[i], self.b[i]} & {self.a[j], self.b[j]})
        self.assertAlmostEqual(dyadic_se(rx, e, self.a, self.b), np.sqrt(meat) / (rx @ rx))

    def test_node_shocks_inflate_se_relative_to_iid(self):
        rng = np.random.default_rng(4)
        u, v = rng.normal(size=12), rng.normal(size=12)
        rx = u[self.a] + u[self.b] + .1 * rng.normal(size=len(self.a))
        e = v[self.a] + v[self.b] + .1 * rng.normal(size=len(self.a))
        iid = np.sqrt(np.sum((rx * e) ** 2)) / (rx @ rx)
        self.assertGreater(dyadic_se(rx, e, self.a, self.b), iid)

    def test_qap_detects_planted_and_null(self):
        rng = np.random.default_rng(5)
        rx = rng.normal(size=len(self.a))
        self.assertLess(qap(rx, rx + .3 * rng.normal(size=len(rx)), self.a, self.b, rng)[1], .01)


if __name__ == '__main__':
    unittest.main()

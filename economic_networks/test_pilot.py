import unittest
import numpy as np
import pandas as pd
import run

class PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run.verify()
        cls.g=run.geography()
        cls.names=cls.g.index.drop('West Bengal')
        cls.c=run.health().loc[cls.names]
        cls.m=run.migration(cls.names)
        cls.p=run.pairs(cls.c,cls.m,cls.g.loc[cls.names,cls.names])

    def test_coverage(self):
        self.assertEqual(self.c.shape,(27,5))
        self.assertEqual(self.c.loc['Andhra Pradesh',2021],4760+7135)
        self.assertEqual(len(self.p),351)
        self.assertEqual(self.g.loc['Sikkim','Assam'],2)
        self.assertEqual(self.g.loc['Kerala','Tamil Nadu'],1)
        self.assertEqual(self.p.migrants.sum(),self.m.values.sum())

    def test_pair_hand_calculation(self):
        r=self.p.iloc[0]
        a,b=self.c.loc[r.a],self.c.loc[r.b]
        gap=abs(np.log((a[2022]+1)/(a[2021]+1))-np.log((b[2022]+1)/(b[2021]+1)))
        self.assertAlmostEqual(r['2022'],gap)

    def test_known_coefficient(self):
        f=self.p.copy()
        f['gap']=3*f.log_tie+f.hops**2+(f.a.eq('Assam')|f.b.eq('Assam'))*10
        self.assertAlmostEqual(run.fit(f),3*np.log(2))

    def test_frozen_snapshot_regression(self):
        self.assertAlmostEqual(run.fit(self.p),-.015096,places=6)
        self.assertAlmostEqual(run.fit(self.p,year=2025),.009371,places=6)

if __name__=='__main__':
    unittest.main()

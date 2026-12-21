"""Checks of units, transforms, coefficient recovery and dyad symmetry."""
import unittest
import numpy as np
import pandas as pd
from scipy.interpolate import CubicSpline
import prepare_geography as geo
import run_geography as analysis


class GeographyTests(unittest.TestCase):
    def test_projection_and_geodesic_units(self):
        # WGS84 equatorial radius times one degree, independently calculated.
        expected_m = 6378137*np.pi/180
        self.assertAlmostEqual(geo.GEOD.inv(0,0,1,0)[2],expected_m,places=6)
        a = geo.GEOD.inv(77.2,28.6,80.3,13.1)[2]
        b = geo.GEOD.inv(80.3,13.1,77.2,28.6)[2]
        self.assertAlmostEqual(a,b,places=6)
        lon,lat = geo.BACK.transform(*geo.FORWARD.transform(80.3,13.1))
        self.assertAlmostEqual(lon,80.3,places=7)
        self.assertAlmostEqual(lat,13.1,places=7)

    def test_known_coefficient_and_endpoint_symmetry(self):
        f = pd.read_csv(analysis.D/'results/analytical_pairs.csv')
        knots = np.quantile(np.log(f.centroid_km),[0,1/3,2/3,1])
        ik = np.quantile(np.log(f.interior_km),[0,1/3,2/3,1])
        basis = CubicSpline(knots,np.eye(4),bc_type='natural')
        self.assertTrue(np.allclose(basis(knots),np.eye(4)))
        self.assertTrue(np.allclose(basis(knots[[0,-1]],2),0))
        # Synthetic response contains known migration, state and nonlinear geography effects.
        state = ((f.a=='Kerala')|(f.b=='Kerala')).astype(float)
        y = 2*f.log_tie.to_numpy()+7*state.to_numpy()+basis(np.log(f.centroid_km))@np.array([1.,3.,-2.,4.])
        value = analysis.fit(f,y,'distance_spline',knots,ik)[0]
        self.assertAlmostEqual(value,2*np.log(2),places=10)
        swapped = f.rename(columns={'a':'b','b':'a'})
        swapped_value = analysis.fit(swapped,y,'distance_spline',knots,ik)[0]
        self.assertAlmostEqual(value,swapped_value,places=10)


if __name__=='__main__':
    unittest.main()

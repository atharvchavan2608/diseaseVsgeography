"""Dyadic-robust and QAP inference for the state migration-dengue slopes (wrap-up, post hoc).

The 351 state pairs share 27 endpoint states, so independent-pair OLS errors are invalid.
Two standard remedies are applied to the frozen geography-audit models without changing them:
  1. Dyadic-cluster-robust variance (Fafchamps & Gubert 2007; Cameron & Miller 2014;
     Aronow, Samii & Assenova 2015): residual products are summed over every pair of
     dyads sharing at least one state.
  2. Double-semi-partialling QAP (Dekker, Krackhardt & Snijders 2007): permute state labels
     of the migration residual (after endpoint effects and geography), keeping the gap fixed.
This inference was not prespecified and the period/model grid was inspected beforehand.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / 'geography_audit'))
import run_geography as geo  # noqa: E402

OUT = D / 'results'
MODELS = ['endpoint_only', 'pilot_hops', 'distance_spline', 'distance_spline_and_hops']
DRAWS, SEED = 9999, 20261222


def data():
    f = pd.read_csv(geo.D / 'results/analytical_pairs.csv')
    c = pd.read_csv(D.parent / 'surveillance_audit/results/extended_cases.csv', index_col=0)
    changes = np.log1p(c).diff(axis=1).iloc[:, 1:]
    gaps = pd.DataFrame({y: np.abs(changes.loc[f.a, y].to_numpy() - changes.loc[f.b, y].to_numpy()) for y in changes})
    import json
    k = json.loads((geo.D / 'results/spline_knots.json').read_text())
    periods = {'earlier_2018_2021': ['2019', '2020', '2021'], 'pilot_2021_2025': ['2022', '2023', '2024', '2025'],
               'extended_2018_2025': list(gaps), 'extended_without_2025': list(gaps)[:-1]}
    return f, gaps, periods, np.array(k['log_centroid_km']), np.array(k['log_interior_km'])


def dyadic_se(rx, e, a, b):
    """Sum score products over all dyad pairs sharing a node (including each dyad with itself)."""
    s = rx * e
    nodes = sorted(set(a) | set(b))
    idx = {n: i for i, n in enumerate(nodes)}
    ia, ib = np.array([idx[x] for x in a]), np.array([idx[x] for x in b])
    share = (ia[:, None] == ia[None]) | (ia[:, None] == ib[None]) | (ib[:, None] == ia[None]) | (ib[:, None] == ib[None])
    meat = s @ share @ s
    return np.sqrt(meat) / (rx @ rx)


def qap(rx, ry, a, b, rng):
    nodes = sorted(set(a) | set(b))
    idx = {n: i for i, n in enumerate(nodes)}
    ia, ib = np.array([idx[x] for x in a]), np.array([idx[x] for x in b])
    M = np.full((len(nodes), len(nodes)), np.nan)
    M[ia, ib] = M[ib, ia] = rx
    obs = np.corrcoef(rx, ry)[0, 1]
    null = np.empty(DRAWS)
    for d in range(DRAWS):
        p = rng.permutation(len(nodes))
        null[d] = np.corrcoef(M[p[ia], p[ib]], ry)[0, 1]
    return obs, (1 + np.sum(np.abs(null) >= abs(obs))) / (1 + DRAWS)


def main():
    OUT.mkdir(exist_ok=True)
    f, gaps, periods, knots, iknots = data()
    rng = np.random.default_rng(SEED)
    rows = []
    for period, years in periods.items():
        y = gaps[years].mean(axis=1).to_numpy()  # one outcome per pair: serial dependence absorbed
        for model in MODELS:
            slope2, _, rx, ry = geo.fit(f, y, model, knots, iknots)
            beta = rx @ ry / (rx @ rx)
            assert np.isclose(beta * np.log(2), slope2)
            e = ry - beta * rx
            se = dyadic_se(rx, e, f.a.to_numpy(), f.b.to_numpy())
            naive = np.sqrt((e @ e) / (len(e) - 1) / (rx @ rx))
            r, p_qap = qap(rx, ry, f.a.to_numpy(), f.b.to_numpy(), rng)
            rows.append(dict(period=period, model=model, slope_per_doubling=slope2, dyadic_se=se * np.log(2),
                             ci95_lo=(beta - 1.96 * se) * np.log(2), ci95_hi=(beta + 1.96 * se) * np.log(2),
                             z_dyadic=beta / se, naive_iid_se=naive * np.log(2), se_ratio_dyadic_to_naive=se / naive,
                             partial_corr=r, qap_dsp_p_two_sided=p_qap))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / 'state_dyadic_inference.csv', index=False)
    with pd.option_context('display.width', 220):
        print(out.round(4).to_string(index=False))


if __name__ == '__main__':
    main()

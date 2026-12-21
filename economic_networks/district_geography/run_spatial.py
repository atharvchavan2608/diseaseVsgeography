"""Neighbour similarity of district changes in positives, samples and positivity (see DESIGN.md)."""
from pathlib import Path
import hashlib
import itertools
import json
import sys
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / 'geography_audit/_deps'))
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer, Geod

CRS = '+proj=laea +lat_0=22 +lon_0=80 +datum=WGS84 +units=m +no_defs'
FORWARD = Transformer.from_crs('EPSG:4326', CRS, always_xy=True)
BACK = Transformer.from_crs(CRS, 'EPSG:4326', always_xy=True)
GEOD = Geod(ellps='WGS84')
OUT = D / 'results'
SEED, DRAWS = 20261222, 9999
KA_BIJAPUR = '76128533B40495457052818'
VARS = {'dP': 'positives', 'dT': 'samples', 'dR': 'positivity'}
# geoBoundaries (older English) name -> LGD district ID used by the panel; reviewed by hand.
NAMES = {'Bagalkot': 524, 'Bangalore': 525, 'Bangalore Rural': 526, 'Belgaum': 527, 'Bellary': 528, 'Bidar': 529,
         'Bijapur': 530, 'Chamarajanagar': 531, 'Chikkaballapura': 630, 'Chikmagalur': 532, 'Chitradurga': 533,
         'Dakshina Kannada': 534, 'Davanagere': 535, 'Dharwad': 536, 'Gadag': 537, 'Gulbarga': 538, 'Hassan': 539,
         'Haveri': 540, 'Kodagu': 541, 'Kolar': 542, 'Koppal': 543, 'Mandya': 544, 'Mysore': 545, 'Raichur': 546,
         'Ramanagara': 631, 'Shimoga': 547, 'Tumkur': 548, 'Udupi': 549, 'Uttara Kannada': 550, 'Yadgir': 635}


def verify():
    for line in (D / 'manifest.txt').read_text().splitlines():
        expected, name = line.split()
        assert hashlib.sha256((D / name).read_bytes()).hexdigest() == expected, name


def geography():
    data = json.loads((D / 'raw/districts.geojson').read_text())
    # 'Bijapur' also names a Chhattisgarh district; keep the Karnataka shape (checked 99.8% inside the state polygon).
    feats = [f for f in data['features'] if f['properties']['shapeName'] in NAMES
             and not (f['properties']['shapeName'] == 'Bijapur' and f['properties']['shapeID'] != KA_BIJAPUR)]
    names = [f['properties']['shapeName'] for f in feats]
    assert sorted(names) == sorted(NAMES), 'name join failed or duplicated'
    geoms, rows = {}, []
    for f in feats:
        g = shape(f['geometry'])
        assert g.is_valid and not g.is_empty
        unit = f'district_{NAMES[f["properties"]["shapeName"]]}'
        p = transform(FORWARD.transform, g)
        geoms[unit] = p
        c = p.centroid
        lon, lat = BACK.transform(c.x, c.y)
        rows.append(dict(unit=unit, source_name=f['properties']['shapeName'], shape_id=f['properties']['shapeID'],
                         area_km2=p.area / 1e6, centroid_lon=lon, centroid_lat=lat, centroid_inside=p.contains(c)))
    units = pd.DataFrame(rows).sort_values('unit').set_index('unit')
    pairs = []
    for a, b in itertools.combinations(units.index, 2):
        ga, gb = geoms[a], geoms[b]
        shared = ga.boundary.intersection(gb.buffer(50)).length / 1000 if ga.distance(gb) < 50 else 0.0
        km = GEOD.inv(units.centroid_lon[a], units.centroid_lat[a], units.centroid_lon[b], units.centroid_lat[b])[2] / 1000
        pairs.append(dict(a=a, b=b, shared_boundary_km=shared, adjacent=shared > 1, centroid_km=km))
    return units, pd.DataFrame(pairs)


def weights(units, pairs, kind):
    idx = {u: i for i, u in enumerate(units.index)}
    n = len(idx)
    W = np.zeros((n, n))
    if kind == 'contiguity':
        for r in pairs[pairs.adjacent].itertuples():
            W[idx[r.a], idx[r.b]] = W[idx[r.b], idx[r.a]] = 1
    else:
        dist = np.zeros((n, n))
        for r in pairs.itertuples():
            dist[idx[r.a], idx[r.b]] = dist[idx[r.b], idx[r.a]] = r.centroid_km
        np.fill_diagonal(dist, np.inf)
        for i in range(n):
            W[i, np.argsort(dist[i])[:4]] = 1
    assert (W.sum(1) > 0).all()
    return W / W.sum(1, keepdims=True)


def moran(x, W):
    z = x - x.mean()
    return float(z @ W @ z / (z @ z))


def panel(years):
    p = pd.read_csv(D.parent / 'denominator_feasibility/results/year_end_panel.csv')
    p['unit'] = p.unit.replace({'ulb_276600': 'district_525'})
    p = p.groupby(['unit', 'year'], as_index=False)[['samples', 'positives']].sum()
    p = p[p.year.isin(years)].sort_values(['unit', 'year'])
    p['lP'], p['lT'] = np.log(p.positives), np.log(p.samples)
    p['lR'] = p.lP - p.lT
    for c in 'PTR':
        p['d' + c] = p.groupby('unit')['l' + c].diff()
    return p.dropna(subset=['dP'])


def arrays(p, units):
    # variable -> (transitions x units) matrix, columns in units.index order
    return {v: p.pivot(index='year', columns='unit', values=v)[units.index].to_numpy() for v in VARS}


def analyse(X, W, perms, dist_log, iu):
    res = {}
    for v, M in X.items():
        obs_t = [moran(row, W) for row in M]
        obs = np.mean(obs_t)
        null = np.array([np.mean([moran(row[pi], W) for row in M]) for pi in perms])
        gap = np.mean(np.abs(M[:, :, None] - M[:, None, :]), axis=0)
        mantel = np.corrcoef(gap[iu], dist_log)[0, 1]
        mnull = np.array([np.corrcoef(gap[np.ix_(pi, pi)][iu], dist_log)[0, 1] for pi in perms[:1999]])
        res[v] = dict(mean_I=obs, perm_mean=null.mean(), perm_sd=null.std(),
                      perm_q025=np.quantile(null, .025), perm_q975=np.quantile(null, .975),
                      p_two_sided=(1 + np.sum(np.abs(null - null.mean()) >= abs(obs - null.mean()))) / (1 + len(null)),
                      per_transition=obs_t, mantel_gap_logdist=mantel,
                      mantel_p_two_sided=(1 + np.sum(np.abs(mnull - mnull.mean()) >= abs(mantel - mnull.mean()))) / (1 + len(mnull)))
    return res


def post_hoc_checks(units, pairs):
    # Added after seeing the primary results (see README): noise share and single-district leverage.
    p = panel(range(2018, 2023)).copy()
    full = pd.read_csv(D.parent / 'denominator_feasibility/results/year_end_panel.csv')
    full['unit'] = full.unit.replace({'ulb_276600': 'district_525'})
    full = full.groupby(['unit', 'year'])[['samples', 'positives']].sum()
    prev = full.groupby(level=0).shift()
    prev.columns = ['samples_prev', 'positives_prev']
    p = p.join(full.join(prev), on=['unit', 'year'], rsuffix='_y')
    pi, pi0 = p.positives / p.samples, p.positives_prev / p.samples_prev
    # Delta-method sampling variance treating counts as Poisson (positives) and binomial (positivity).
    noise = {'dP': 1 / p.positives + 1 / p.positives_prev, 'dR': (1 - pi) / p.positives + (1 - pi0) / p.positives_prev}
    rows = [dict(variable=VARS[v], observed_var=float(p[v].var()), mean_sampling_var=float(noise[v].mean()),
                 noise_share=float(noise[v].mean() / p[v].var())) for v in noise]
    pd.DataFrame(rows).to_csv(OUT / 'sampling_noise_share.csv', index=False)
    print(pd.DataFrame(rows).round(4).to_string(index=False))
    X = arrays(p, units)
    loo = []
    for drop in range(len(units)):
        keep = [i for i in range(len(units)) if i != drop]
        sub = pairs[pairs.adjacent & pairs.a.isin(units.index[keep]) & pairs.b.isin(units.index[keep])]
        # A district whose only in-state neighbour was dropped becomes isolated; drop it too.
        connected = set(sub.a) | set(sub.b)
        keep = np.array([i for i in keep if units.index[i] in connected])
        W = weights(units.iloc[keep], sub, 'contiguity')
        loo.append(dict(dropped=units.index[drop], isolates_removed=len(units) - 1 - len(keep), **{VARS[v]: np.mean([moran(r[keep], W) for r in M]) for v, M in X.items()}))
    loo = pd.DataFrame(loo)
    loo.to_csv(OUT / 'leave_one_district_out.csv', index=False)
    print(loo.describe().loc[['min', 'max']].round(4).to_string())
    print(loo.loc[loo.samples.idxmin()].to_dict(), loo.loc[loo.positivity.idxmax()].to_dict())


def holm(pvals):
    order = np.argsort(pvals)
    adj = np.empty(len(pvals))
    running = 0
    for rank, i in enumerate(order):
        running = max(running, (len(pvals) - rank) * pvals[i])
        adj[i] = min(1, running)
    return adj


def main():
    verify()
    OUT.mkdir(exist_ok=True)
    units, pairs = geography()
    assert units.centroid_inside.all()
    units.to_csv(OUT / 'district_units.csv')
    pairs.to_csv(OUT / 'district_pairs.csv', index=False)
    print('adjacent pairs', int(pairs.adjacent.sum()), '| smallest shared boundary among adjacent (km)',
          round(pairs[pairs.adjacent].shared_boundary_km.min(), 2),
          '| touching but <=1 km:', int(((pairs.shared_boundary_km > 0) & ~pairs.adjacent).sum()))
    rng = np.random.default_rng(SEED)
    n = len(units)
    perms = [rng.permutation(n) for _ in range(DRAWS)]
    iu = np.triu_indices(n, 1)
    dmat = np.zeros((n, n))
    idx = {u: i for i, u in enumerate(units.index)}
    for r in pairs.itertuples():
        dmat[idx[r.a], idx[r.b]] = dmat[idx[r.b], idx[r.a]] = r.centroid_km
    dist_log = np.log(dmat[iu])
    rows = []
    for label, years, kind in [('primary_contiguity_2018_2022', range(2018, 2023), 'contiguity'),
                               ('knn4_2018_2022', range(2018, 2023), 'knn4'),
                               ('contiguity_2018_2023', range(2018, 2024), 'contiguity')]:
        p = panel(years)
        assert p.unit.nunique() == n and set(p.unit) == set(units.index)
        X = arrays(p, units)
        W = weights(units, pairs, kind)
        res = analyse(X, W, perms, dist_log, iu)
        tr = sorted(p.year.unique())
        for v, r in res.items():
            row = dict(spec=label, variable=VARS[v], transitions=len(tr), **{k: r[k] for k in ['mean_I', 'perm_mean', 'perm_sd', 'perm_q025', 'perm_q975', 'p_two_sided', 'mantel_gap_logdist', 'mantel_p_two_sided']})
            row.update({f'I_end_{y}': i for y, i in zip(tr, r['per_transition'])})
            rows.append(row)
        if label.startswith('primary'):
            # Descriptive bivariate: own dP against neighbours' mean dT and dR, pooled over demeaned transitions.
            z = {v: M - M.mean(1, keepdims=True) for v, M in X.items()}
            biv = {f'corr_own_dP_neighbour_{VARS[v]}': float(np.corrcoef(z['dP'].ravel(), (z[v] @ W.T).ravel())[0, 1]) for v in ['dT', 'dR', 'dP']}
            (OUT / 'bivariate_neighbour_correlations.json').write_text(json.dumps(biv, indent=2) + '\n')
            print(biv)
    post_hoc_checks(units, pairs)
    out = pd.DataFrame(rows)
    prim = out.spec.eq('primary_contiguity_2018_2022')
    out.loc[prim, 'p_holm_primary'] = holm(out.loc[prim, 'p_two_sided'].to_numpy())
    out.to_csv(OUT / 'moran_summary.csv', index=False)
    with pd.option_context('display.width', 250, 'display.max_columns', 30):
        print(out.round(4).to_string(index=False))


def plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    m = pd.read_csv(OUT / 'moran_summary.csv')
    specs = {'primary_contiguity_2018_2022': 'Contiguity, 2018-22 (primary)', 'knn4_2018_2022': '4 nearest, 2018-22', 'contiguity_2018_2023': 'Contiguity, 2018-23'}
    labels = {'positives': 'Reported positives', 'samples': 'Samples tested', 'positivity': 'Positivity'}
    colors = {'positives': '#2563eb', 'samples': '#b45309', 'positivity': '#475467'}
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    y = 0
    ticks = []
    for v in labels:
        for s, name in specs.items():
            r = m[(m.spec == s) & (m.variable == v)].iloc[0]
            ax.plot([r.perm_q025, r.perm_q975], [y, y], color='#d0d5dd', lw=6, solid_capstyle='butt')
            ax.scatter(r.mean_I, y, color=colors[v], s=42 if s.startswith('primary') else 22, zorder=3,
                       marker='o' if s.startswith('primary') else 'D')
            ticks.append((y, f'{labels[v]} | {name}'))
            y -= 1
        y -= .6
    ax.axvline(0, color='#98a2b3', lw=.8)
    ax.set_yticks([t[0] for t in ticks]); ax.set_yticklabels([t[1] for t in ticks], fontsize=8)
    ax.set_xlabel("Mean Moran's I over annual changes; grey = 95% range under random relabelling", fontsize=9)
    ax.spines[['top', 'right', 'left']].set_visible(False); ax.tick_params(axis='y', length=0)
    fig.suptitle('Neighbouring districts share changes in testing; positivity shows no detectable clustering', x=.02, ha='left', fontsize=12)
    fig.text(.02, .01, '30 Karnataka districts (BBMP in Bengaluru Urban), changes in log year-end totals. Exploratory; reporting aggregates, not incidence.', fontsize=7, color='#475467')
    fig.tight_layout(rect=(0, .04, 1, .93))
    fig.savefig(OUT / 'neighbour_similarity.png', dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    main()
    plot()

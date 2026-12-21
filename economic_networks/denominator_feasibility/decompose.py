"""Decompose annual changes in reported positives into sample volume and positivity.

Exploratory; see DESIGN_decomposition.md. Uses year-end cumulative snapshots only.
"""
import json
import numpy as np
import pandas as pd
from audit_karnataka import D, canonical_units, verify

OUT = D / 'results'
PRIMARY = list(range(2018, 2023))
SECONDARY = list(range(2018, 2024))


def load():
    f = pd.read_csv(D / 'raw/ka_dengue.csv', dtype=str, keep_default_na=False)
    f['date'] = pd.to_datetime(f['metadata.recordDate'].str[:10])
    f['unit'] = canonical_units(f).replace({'district_738': 'district_528'})  # Vijayanagar into Ballari
    for c in ['cumulative.tested', 'cumulative.positive.total']:
        f[c] = pd.to_numeric(f[c], errors='coerce')
    f['year'] = f.date.dt.year
    f = f[f.year.between(2018, 2023)]
    # 2023 and earlier have no conflicting unit-dates; Vijayanagar merge needs summing per date.
    g = f.groupby(['unit', 'date'], as_index=False)[['cumulative.tested', 'cumulative.positive.total']].sum(min_count=1)
    g['year'] = g.date.dt.year
    return g.rename(columns={'cumulative.tested': 'samples', 'cumulative.positive.total': 'positives'})


def year_end(g):
    end = g[(g.date.dt.month == 12) & (g.date.dt.day == 31)].set_index(['unit', 'year'])[['samples', 'positives']]
    assert len(end) == 31 * 6, len(end)
    # Revision check: later-in-year values (from 1 March, past the January carryover) above year end.
    later = g[g.date.dt.month >= 3].groupby(['unit', 'year'])[['samples', 'positives']].max()
    chk = later.join(end, rsuffix='_end')
    chk['samples_excess'] = chk.samples / chk.samples_end - 1
    chk['positives_excess'] = chk.positives / chk.positives_end - 1
    chk[['samples', 'samples_end', 'samples_excess', 'positives', 'positives_end', 'positives_excess']].to_csv(OUT / 'year_end_revision_check.csv')
    return end, chk


def decompose(panel, years):
    p = panel[panel.year.isin(years)].sort_values(['unit', 'year']).copy()
    p['lP'], p['lT'] = np.log(p.positives), np.log(p.samples)
    p['lR'] = p.lP - p.lT
    for c in ['lP', 'lT', 'lR']:
        p['d' + c[1]] = p.groupby('unit')[c].diff()
    p = p.dropna(subset=['dP'])
    return p


def ols_slope(x, y):
    # Undefined when the regressor does not vary.
    return np.polyfit(x, y, 1)[0] if np.ptp(x) > 1e-12 else np.nan


def stats(d):
    vP = d.dP.var()
    slope = ols_slope(d.dT, d.dP)
    w = d.copy()
    for c in ['dP', 'dT']:
        w[c] = w[c] - w.groupby('year')[c].transform('mean')
    slope_fe = ols_slope(w.dT, w.dP)
    return dict(n=len(d), var_dP=vP, share_samples=d.dT.var() / vP, share_positivity=d.dR.var() / vP,
                share_2cov=2 * np.cov(d.dT, d.dR)[0, 1] / vP, slope_dP_on_dT=slope, slope_with_year_fe=slope_fe,
                corr_dP_dT=np.corrcoef(d.dP, d.dT)[0, 1] if np.ptp(d.dT) > 1e-12 else np.nan,
                sd_dT=d.dT.std(), sd_dR=d.dR.std())


def bootstrap(d, draws=2000, seed=20261221):
    rng = np.random.default_rng(seed)
    units = d.unit.unique()
    by = {u: d[d.unit == u] for u in units}
    out = []
    for _ in range(draws):
        s = pd.concat([by[u] for u in rng.choice(units, len(units))])
        out.append([np.polyfit(s.dT, s.dP, 1)[0], s.dR.var() / s.dP.var()])
    return np.percentile(np.array(out), [2.5, 97.5], axis=0)


def seasonal(g):
    # State month-end snapshots where all 31 units report on the same date.
    n = g.groupby('date').unit.nunique()
    full = g[g.date.isin(n[n == 31].index)]
    tot = full.groupby('date')[['samples', 'positives']].sum()
    tot['ym'] = tot.index.to_period('M')
    me = tot.groupby('ym').tail(1).copy()
    me = me[me.index.month == me.index.to_period('M').to_timestamp('M').month]
    me['year'] = me.index.year
    me['month'] = me.index.month
    me['last_day_gap'] = (me.index.to_period('M').to_timestamp('M') - me.index).days
    rows = []
    for y, s in me.groupby('year'):
        s = s.sort_values('month')
        prev = s[['samples', 'positives']].shift()
        prev.iloc[0] = 0 if s.month.iloc[0] == 1 else np.nan  # cumulative resets each 1 January
        inc = s[['samples', 'positives']] - prev
        for (idx, r), (_, i) in zip(s.iterrows(), inc.iterrows()):
            rows.append(dict(year=y, month=r.month, snapshot=idx.date(), days_before_month_end=r.last_day_gap,
                             cum_samples=r.samples, cum_positives=r.positives,
                             inc_samples=i.samples, inc_positives=i.positives))
    m = pd.DataFrame(rows)
    m['positivity'] = m.inc_positives / m.inc_samples
    return m


def main():
    verify()
    g = load()
    end, chk = year_end(g)
    panel = end.reset_index()
    panel.to_csv(OUT / 'year_end_panel.csv', index=False)
    big = chk[(chk.samples_excess > .05) | (chk.positives_excess > .05)]
    print('unit-years where a Mar-Dec value exceeds year end by >5%:', len(big))
    print(big[['samples', 'samples_end', 'positives', 'positives_end']].to_string())

    state = panel.groupby('year')[['samples', 'positives']].sum()
    state['positivity'] = state.positives / state.samples
    print(state.to_string())

    merged = panel.copy()
    merged['unit'] = merged.unit.replace({'ulb_276600': 'district_525'})
    merged = merged.groupby(['unit', 'year'], as_index=False)[['samples', 'positives']].sum()

    results = []
    for label, data, years in [('primary_2018_2022', panel, PRIMARY), ('with_2023', panel, SECONDARY),
                               ('bbmp_merged_2018_2022', merged, PRIMARY)]:
        d = decompose(data, years)
        s = stats(d)
        lo, hi = bootstrap(d)
        s.update(label=label, units=d.unit.nunique(), slope_boot_lo=lo[0], slope_boot_hi=hi[0],
                 share_positivity_boot_lo=lo[1], share_positivity_boot_hi=hi[1])
        loo_t = [stats(d[d.year != y])['slope_dP_on_dT'] for y in sorted(d.year.unique())]
        loo_u = [stats(d[d.unit != u])['slope_dP_on_dT'] for u in d.unit.unique()]
        s.update(loo_transition_min=min(loo_t), loo_transition_max=max(loo_t), loo_unit_min=min(loo_u), loo_unit_max=max(loo_u))
        results.append(s)
        if label == 'primary_2018_2022':
            d.to_csv(OUT / 'district_transitions.csv', index=False)
            by_year = pd.DataFrame({y: stats(x) for y, x in d.groupby('year')}).T.rename_axis('transition_end_year')
            by_year.to_csv(OUT / 'decomposition_by_transition.csv')
            print(by_year[['n', 'share_samples', 'share_positivity', 'slope_dP_on_dT', 'corr_dP_dT']].to_string())
    # State level: one series, so only describe.
    st = state.copy()
    st['dP'], st['dT'] = np.log(st.positives).diff(), np.log(st.samples).diff()
    st['dR'] = st.dP - st.dT
    st.to_csv(OUT / 'state_year_end.csv')
    res = pd.DataFrame(results).set_index('label')
    res.to_csv(OUT / 'decomposition_summary.csv')
    print(res.T.to_string())
    print(st.to_string())

    m = seasonal(g)
    m.to_csv(OUT / 'state_monthly_increments.csv', index=False)
    ok = m[(m.inc_samples > 0) & (m.inc_positives >= 0)]
    piv = ok.pivot(index='month', columns='year', values='positivity')
    print((piv * 100).round(1).to_string())
    within = []
    for y, s in ok.groupby('year'):
        within.append(dict(year=y, months=len(s), corr_log_samples_positivity=np.corrcoef(np.log(s.inc_samples), s.positivity)[0, 1],
                           positivity_min=s.positivity.min(), positivity_max=s.positivity.max(),
                           annual_positivity=state.positivity.get(y, np.nan)))
    within = pd.DataFrame(within)
    within.to_csv(OUT / 'seasonal_positivity_summary.csv', index=False)
    print(within.to_string(index=False))
    print('monthly rows', len(m), 'usable', len(ok), 'negative or missing increments', len(m) - len(ok))


if __name__ == '__main__':
    main()


def plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    d = pd.read_csv(OUT / 'district_transitions.csv')
    st = pd.read_csv(OUT / 'state_year_end.csv', index_col=0)
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.6))
    a.axhline(0, color='#d0d5dd', lw=.8); a.axvline(0, color='#d0d5dd', lw=.8)
    lim = [-3.6, 3.6]
    a.plot(lim, lim, color='#98a2b3', lw=1, ls='--')
    a.text(2.3, 2.75, 'positivity\nunchanged', color='#667085', fontsize=8, ha='right')
    a.scatter(d.dT, d.dP, s=18, color='#2563eb', alpha=.7, edgecolor='none')
    bb = d[d.unit == 'ulb_276600']
    a.scatter(bb.dT, bb.dP, s=36, facecolor='none', edgecolor='#b45309', lw=1.4, label='Bengaluru city (BBMP)')
    a.set(xlim=lim, ylim=lim, xlabel='Change in log samples tested', ylabel='Change in log reported positives')
    a.set_title('District-year changes, 2018-2022 (n=124)', loc='left', fontsize=10)
    a.legend(fontsize=8, loc='lower right', frameon=False)
    b.plot(st.index, st.samples, marker='o', color='#b45309', label='Samples tested')
    b.plot(st.index, st.positives, marker='o', color='#2563eb', label='Positive (IgM + NS1)')
    for y, r in st.iterrows():
        b.annotate(f'{r.positivity:.0%}', (y, r.positives), textcoords='offset points', xytext=(0, 8), ha='center', fontsize=8, color='#2563eb')
    b.set_yscale('log'); b.set_xticks(st.index)
    b.set_title('Karnataka year-end totals (positivity labelled)', loc='left', fontsize=10)
    b.legend(fontsize=8, frameon=False, loc='upper left')
    for ax in (a, b):
        ax.spines[['top', 'right']].set_visible(False)
    fig.suptitle('Reported dengue changes travel with testing volume', x=.02, ha='left', fontsize=13)
    fig.text(.02, .01, 'ARTPARK standardized Karnataka bulletins; 31 Dec snapshots. 2023 samples verified against a bulletin; 2023 positives 14% below NCVBDC. Reporting aggregates, not incidence.', fontsize=7, color='#475467')
    fig.tight_layout(rect=(0, .04, 1, .94))
    fig.savefig(OUT / 'positives_vs_samples.png', dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    plot()

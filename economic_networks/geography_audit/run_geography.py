"""Prespecified exploratory distance comparisons; no independent-dyad inference."""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from scipy.interpolate import CubicSpline

D = Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import run as pilot

MODELS = ['endpoint_only','pilot_hops','log_distance','distance_spline','distance_spline_and_hops','interior_distance_spline']


def fit(frame,y,model,knots,interior_knots):
    names = sorted(set(frame.a)|set(frame.b))
    ends = np.column_stack([((frame.a==n)|(frame.b==n)).astype(float) for n in names])
    nuisance = [ends]
    if model in ['pilot_hops','distance_spline_and_hops']:
        nuisance.append(pd.get_dummies(frame.hops,drop_first=True,dtype=float).values)
    if model == 'log_distance':
        nuisance.append(np.log(frame.centroid_km).to_numpy()[:,None])
    if model in ['distance_spline','distance_spline_and_hops','interior_distance_spline']:
        x = np.log(frame.interior_km if model=='interior_distance_spline' else frame.centroid_km)
        k = interior_knots if model=='interior_distance_spline' else knots
        spline = CubicSpline(k,np.eye(4),bc_type='natural',extrapolate=False)
        nuisance.append(spline(x)[:,1:])
    z = np.column_stack(nuisance)
    x = frame.log_tie.to_numpy()
    X = np.column_stack([z,x])
    coef,_,rank,_ = np.linalg.lstsq(X,y,rcond=None)
    assert rank==X.shape[1] and np.isfinite(X).all()
    residual_x = x-z@np.linalg.lstsq(z,x,rcond=None)[0]
    residual_y = y-z@np.linalg.lstsq(z,y,rcond=None)[0]
    assert np.isclose(coef[-1],residual_x@residual_y/(residual_x@residual_x))
    return coef[-1]*np.log(2),np.std(residual_x),residual_x,residual_y


def main():
    pilot.verify()
    f = pd.read_csv(D.parent/'results/pairs.csv')
    geography = pd.read_csv(D/'results/centroid_pairs.csv')
    # Merge with an order-independent key, maintaining frozen pair order.
    for table in [f,geography]:
        table['key'] = ['|'.join(sorted([a,b])) for a,b in zip(table.a,table.b)]
        assert table.key.is_unique
    f = f.merge(geography[['key','centroid_km','interior_km']],on='key',validate='one_to_one',how='left')
    assert len(f)==351 and not f.isna().any().any()
    c = pd.read_csv(D.parent/'surveillance_audit/results/extended_cases.csv',index_col=0)
    assert len(c)==27 and set(c.index)==set(f.a)|set(f.b)
    changes = np.log1p(c).diff(axis=1).iloc[:,1:]
    gaps = pd.DataFrame({y:np.abs(changes.loc[f.a,y].to_numpy()-changes.loc[f.b,y].to_numpy()) for y in changes})
    knots = np.quantile(np.log(f.centroid_km),[0,1/3,2/3,1])
    interior_knots = np.quantile(np.log(f.interior_km),[0,1/3,2/3,1])
    (D/'results/spline_knots.json').write_text(json.dumps({'log_centroid_km':knots.tolist(),'log_interior_km':interior_knots.tolist()},indent=2)+'\n')
    periods = {'earlier_2018_2021':['2019','2020','2021'], 'pilot_2021_2025':['2022','2023','2024','2025'],
               'extended_2018_2025':list(gaps), 'extended_without_2025':list(gaps)[:-1]}
    rows,deletions,annual = [],[],[]
    for period,years in periods.items():
        y = gaps[years].mean(axis=1).to_numpy()
        for model in MODELS:
            slope,sd,rx,ry = fit(f,y,model,knots,interior_knots)
            drops = []
            for state in c.index:
                keep = ((f.a!=state)&(f.b!=state)).to_numpy()
                value = fit(f.loc[keep],y[keep],model,knots,interior_knots)[0]
                drops.append(value)
                deletions.append(dict(period=period,model=model,omitted_state=state,slope=value))
            rows.append(dict(period=period,model=model,slope=slope,residual_log_tie_sd=sd,
                             partial_r_squared=np.corrcoef(rx,ry)[0,1]**2,
                             state_deletion_min=min(drops),state_deletion_max=max(drops)))
            if period=='extended_2018_2025':
                for year in years:
                    value = fit(f,gaps[year].to_numpy(),model,knots,interior_knots)[0]
                    annual.append(dict(model=model,ending_year=year,slope=value,
                                       slope_omit_this_transition=fit(f,gaps[[v for v in years if v!=year]].mean(axis=1).to_numpy(),model,knots,interior_knots)[0]))
                f[model+'_residual_tie'] = rx
                f[model+'_residual_gap'] = ry
    summary = pd.DataFrame(rows)
    summary.to_csv(D/'results/model_comparison.csv',index=False)
    pd.DataFrame(deletions).to_csv(D/'results/state_deletions.csv',index=False)
    pd.DataFrame(annual).to_csv(D/'results/annual_slopes.csv',index=False)
    f.to_csv(D/'results/analytical_pairs.csv',index=False)
    old = pd.read_csv(D.parent/'surveillance_audit/results/period_slopes.csv').set_index('period')
    for period in periods:
        for model,column in [('pilot_hops','with_hops'),('endpoint_only','without_hops')]:
            value = summary[(summary.period==period)&(summary.model==model)].slope.iloc[0]
            assert np.isclose(value,old.loc[period,column])
    print(summary.to_string(index=False))
    print('Annual slopes\n',pd.DataFrame(annual).pivot(index='ending_year',columns='model',values='slope').to_string())
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax = plt.subplots(figsize=(9,5))
    labels = {'endpoint_only':'State effects only','pilot_hops':'Border-hop categories',
              'log_distance':'Log centroid distance','distance_spline':'Curved distance adjustment',
              'distance_spline_and_hops':'Curved distance + border hops','interior_distance_spline':'Interior-point distance'}
    colors = ['#98a2b3','#2563eb','#d97706','#059669']
    for n,period in enumerate(periods):
        values = summary[summary.period==period].set_index('model').loc[MODELS]
        ax.scatter(values.slope,np.arange(len(MODELS))+(n-1.5)*.14,label=period.replace('_',' '),color=colors[n],s=30)
    ax.axvline(0,color='#667085',lw=1)
    ax.set_yticks(range(len(MODELS)),[labels[m] for m in MODELS]);ax.invert_yaxis()
    ax.set_xlabel('Change in dengue dissimilarity per doubling of migration stock\nNegative = more similar reported annual changes')
    ax.set_title('Does the migration pattern survive continuous geography?',loc='left')
    ax.spines[['top','right']].set_visible(False)
    ax.legend(fontsize=8,loc='best')
    fig.text(.02,.01,'Exploratory estimates, not causal effects. No independence-based error bars; 27 states share 351 pairs.',fontsize=8)
    fig.tight_layout(rect=(0,.05,1,1));fig.savefig(D/'results/geography_comparison.png',dpi=160);plt.close(fig)


if __name__=='__main__':
    main()

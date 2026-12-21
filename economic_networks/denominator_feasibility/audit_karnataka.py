"""Exploratory quality/coverage audit of public aggregate dengue summaries."""
from pathlib import Path
import hashlib
import json
import calendar
import numpy as np
import pandas as pd

D=Path(__file__).resolve().parent
METRICS=['daily.suspected','daily.tested','daily.positive.igm','daily.positive.ns1','daily.positive.total','daily.deaths',
         'cumulative.suspected','cumulative.tested','cumulative.positive.igm','cumulative.positive.ns1','cumulative.positive.total','cumulative.deaths',
         'daily.positive.other','cumulative.positive.other']


def canonical_units(f):
    # BBMP is a separate source row within Bengaluru Urban, not a second district.
    bbmp=f['location.admin3.ID'].eq('ulb_276600')|f['location.admin3.name'].str.upper().eq('BBMP')
    return f['location.admin2.ID'].where(~bbmp,'ulb_276600')


def verify():
    for line in (D/'manifest.txt').read_text().splitlines():
        expected,name=line.split()
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==expected,name


def main():
    verify()
    out=D/'results';out.mkdir(exist_ok=True)
    f=pd.read_csv(D/'raw/ka_dengue.csv',dtype=str,keep_default_na=False)
    assert len(f)==76114 and len(f.columns)==28
    assert set(f['metadata.diseaseName'].str.upper())=={'DENGUE'}
    assert set(f['metadata.diseaseCode'])=={'ICD11_1D2Z'}
    f['date']=pd.to_datetime(f['metadata.recordDate'],format='ISO8601',utc=True).dt.tz_localize(None)
    assert f.date.dt.hour.eq(0).all()
    f['unit']=canonical_units(f)
    f['year']=f.date.dt.year
    f['source_row']=np.arange(len(f))+2
    locations=f[['unit','location.admin2.ID','location.admin2.name','location.admin3.ID','location.admin3.name','location.admin.hierarchy']].drop_duplicates()
    locations.to_csv(out/'location_labels.csv',index=False)
    problems=[]
    for c in METRICS:
        raw=f[c].copy();f[c]=pd.to_numeric(raw,errors='coerce')
        for token,count in raw[(raw!='')&f[c].isna()].value_counts().items():
            problems.append(dict(column=c,token=token,count=count))
    pd.DataFrame(problems).to_csv(out/'nonnumeric_tokens.csv',index=False)
    assert not (f[METRICS]<0).any().any()
    # Collapse only identical numeric payloads. Conflicting keys remain unresolved.
    keys=['unit','date']
    duplicates=f[f.duplicated(keys,keep=False)]
    duplicates[keys+['source_row']+METRICS].to_csv(out/'duplicate_rows.csv',index=False)
    payload=f.drop_duplicates(keys+METRICS).copy()
    conflicts=payload[payload.duplicated(keys,keep=False)]
    conflicts[keys+['source_row']+METRICS].to_csv(out/'conflicting_rows.csv',index=False)
    clean=payload[~payload.duplicated(keys,keep=False)].sort_values(keys).copy()
    assert not clean.duplicated(keys).any()
    coverage=[]
    for (unit,year),g in clean.groupby(['unit','year']):
        end=min(pd.Timestamp(year,12,31),clean.date.max())
        start=pd.Timestamp(year,1,1)
        coverage.append(dict(unit=unit,year=year,rows=len(g),first=g.date.min(),last=g.date.max(),
                             window_days=(end-start).days+1,calendar_days=365+calendar.isleap(year),
                             tested_present=g['cumulative.tested'].notna().sum(),positive_present=g['cumulative.positive.total'].notna().sum(),
                             missing_daily_other=g['daily.positive.other'].isna().sum()))
    pd.DataFrame(coverage).to_csv(out/'unit_year_coverage.csv',index=False)
    years=clean.groupby('year').agg(rows=('unit','size'),units=('unit','nunique'),report_dates=('date','nunique'),first=('date','min'),last=('date','max'))
    years.to_csv(out/'year_coverage.csv')
    # Within-year changes only; report-date gaps stay explicit, never impute zeros.
    group=clean.groupby(['unit','year'])
    clean['days_since_previous']=group.date.diff().dt.days
    for field in ['tested','positive.total']:
        clean['delta_'+field]=group['cumulative.'+field].diff()
    clean['same_year_previous']=clean.days_since_previous.notna()
    clean['daily_positive_exceeds_tested']=clean['daily.positive.total']>clean['daily.tested']
    clean['cumulative_positive_exceeds_tested']=clean['cumulative.positive.total']>clean['cumulative.tested']
    clean['negative_test_delta']=clean['delta_tested']<0
    clean['negative_positive_delta']=clean['delta_positive.total']<0
    clean['daily_test_mismatch']=clean.days_since_previous.eq(1)&clean.delta_tested.notna()&~np.isclose(clean.delta_tested,clean['daily.tested'],equal_nan=False)
    clean['daily_positive_mismatch']=clean.days_since_previous.eq(1)&clean['delta_positive.total'].notna()&~np.isclose(clean['delta_positive.total'],clean['daily.positive.total'],equal_nan=False)
    flags=['daily_positive_exceeds_tested','cumulative_positive_exceeds_tested','negative_test_delta','negative_positive_delta','daily_test_mismatch','daily_positive_mismatch']
    clean.groupby('year')[flags].sum().to_csv(out/'year_quality_flags.csv')
    clean[clean[flags].any(axis=1)][keys+['year','source_row','days_since_previous']+METRICS+['delta_tested','delta_positive.total']+flags].to_csv(out/'flagged_rows.csv',index=False)
    # Same-date source snapshot sums, not sums of asynchronous district maxima.
    totals=clean.groupby('date').agg(units=('unit','nunique'),tested=('cumulative.tested',lambda x:x.sum(min_count=len(x))),positive=('cumulative.positive.total',lambda x:x.sum(min_count=len(x))))
    totals['year']=totals.index.year
    terminal=totals.groupby('year').tail(1).copy()
    national=pd.read_csv(D.parent/'surveillance_audit/results/extended_cases.csv',index_col=0).loc['Karnataka']
    terminal['ncvbdc_annual']=[national.get(str(y),np.nan) for y in terminal.year]
    terminal['calendar_year_end_snapshot']=(terminal.index.month==12)&(terminal.index.day==31)
    terminal['difference_from_annual']=(terminal.positive-terminal.ncvbdc_annual).where(terminal.calendar_year_end_snapshot)
    terminal.to_csv(out/'terminal_state_reconciliation.csv')
    first=totals.groupby('year').head(1)
    first.to_csv(out/'first_state_snapshots.csv')
    # Keep both numerator and denominator with report dates; no incidence/risk claim.
    audit_cols=keys+['year','source_row','days_since_previous','cumulative.tested','cumulative.positive.total','delta_tested','delta_positive.total']+flags
    clean[audit_cols].to_csv(out/'audited_report_rows.csv',index=False)
    overview={'raw_rows':len(f),'numeric_payload_duplicates_removed':len(f)-len(payload),
              'conflicting_unit_dates':len(conflicts[keys].drop_duplicates()),'conflicting_rows_excluded':len(conflicts),
              'unique_unambiguous_unit_dates':len(clean),'nonnumeric_cells':sum(p['count'] for p in problems)}
    (out/'overview.json').write_text(json.dumps(overview,indent=2)+'\n')
    print(overview)
    print(years.to_string())
    print(clean.groupby('year')[flags].sum().to_string())
    print('Terminal snapshots\n',terminal.to_string())


if __name__=='__main__':
    main()

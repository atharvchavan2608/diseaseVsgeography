"""Offline source audit and exploratory temporal extension; frozen pilot untouched."""
from pathlib import Path
import hashlib
import re
import sys
import numpy as np
import pandas as pd
from bs4 import BeautifulSoup
from pypdf import PdfReader

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
import run as pilot


def current_table():
    soup = BeautifulSoup((pilot.RAW/'dengue.html').read_bytes(), 'html.parser')
    table, = [t for t in soup.select('table') if 'Karnataka' in t.text]
    values = {}
    aliases = {**pilot.ALIASES, 'J & K':'Jammu & Kashmir',
               'A& N Island':'Andaman & Nicobar Islands',
               'D&N Haveli':'Dadra & Nagar Haveli', 'Puduchery':'Puducherry'}
    for row in table.select('tr')[2:]:
        cells = [c.get_text(strip=True) for c in row.select('td,th')]
        if cells[0] == 'Daman & Diu':
            cells = [''] + cells
        name = cells[1].rstrip('*')
        name = aliases.get(name, name)
        if name == 'Ladakh':
            assert not any(x.isdigit() for x in cells[2:])
            continue
        assert name not in values
        values[name] = [int(x) if x.isdigit() else np.nan for x in cells[2:12:2]]
    return pd.DataFrame(values, index=range(2021,2026)).T


def parliament():
    text = PdfReader(D/'raw/rajya_sabha_1865_2025.pdf').pages[1].extract_text()
    values = {}
    for line in text.splitlines():
        match = re.fullmatch(r'(.*?)\s+(\d+)\s+(\d+)', line)
        if not match:
            continue
        name = re.sub(r'^\d+\s+', '', match[1]).strip()
        if name == 'Delhi':
            name = 'NCT of Delhi'
        assert name not in values
        values[name] = [int(match[2]), int(match[3])]
    f = pd.DataFrame(values, index=['cases','deaths']).T
    assert len(f) == 37  # 36 numeric geographic rows, plus total; WB missing
    assert np.array_equal(f.drop('Total').sum(), f.loc['Total'])
    assert tuple(f.loc['Total']) == (113440,94)
    assert f.loc['Arunachal Pradesh','cases'] == 412
    return f


def earlier_parliament():
    text = PdfReader(D/'raw/lok_sabha_3255_2022.pdf').pages[2].extract_text()
    values = {}
    for line in text.splitlines():
        match = re.fullmatch(r'(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s*',line)
        if not match:
            continue
        name = re.sub(r'^\d+\s+', '',match[1]).strip()
        if name == 'Sl. No. State/UT':
            continue
        if name == 'Delhi':
            name = 'NCT of Delhi'
        assert name not in values
        values[name] = list(map(int,match.groups()[1:]))
    frame = pd.DataFrame(values,index=['2019','2020','2021']).T
    assert len(frame) == 37
    return frame


def main():
    pilot.verify()
    for line in (D/'manifest.txt').read_text().splitlines():
        checksum, name = line.split()
        assert hashlib.sha256((D/name).read_bytes()).hexdigest() == checksum, name
    out = D/'results'
    out.mkdir(exist_ok=True)
    old = pd.read_csv(D/'envistats_transcription.csv', index_col='state')
    assert old.index.is_unique and len(old) == 37
    # Published blanks remain missing; sum reconciliation does not establish true zeros.
    reconciliation = old.drop('Total').sum() - old.loc['Total']
    reconciliation.to_csv(out/'envistats_total_differences.csv',header=['sum_minus_published_total'])
    # Visually rechecked: source's 2019 rows sum to 157315, not its printed 156399.
    assert reconciliation.to_dict() == {'2018':0.,'2019':916.,'2020':0.,'2021':0.,'2022':0.,'2023_partial':0.}
    current = current_table()
    checked = earlier_parliament()
    checked.to_csv(out/'parliament_2019_2021.csv')
    common_earlier = old.index.intersection(checked.index).drop('West Bengal')
    differences = old.loc[common_earlier,['2019','2020','2021']] - checked.loc[common_earlier]
    assert (differences.fillna(0) == 0).all().all()
    assert differences.notna().sum().sum() == 103
    differences.to_csv(out/'earlier_release_differences.csv')
    assert checked.loc['West Bengal','2019'] == 47928 and old.loc['West Bengal','2019'] == 0
    assert checked['2019'].sum() == 205243
    text = PdfReader(D/'raw/lok_sabha_309_2023.pdf').pages[2].extract_text()
    totals = {int(y):int(n) for y,n in re.findall(r'^(\d{4})\s+\d+\s+(\d+)\s*$',text,re.M)}
    assert totals[2019] == checked['2019'].sum()
    pd.Series(totals,name='national_cases').to_csv(out/'parliament_national_totals.csv')
    common = old.index.intersection(current.index).drop('Total')
    overlap = old.loc[common,['2021','2022']] - current.loc[common,[2021,2022]].set_axis(['2021','2022'],axis=1)
    assert (overlap == 0).all().all()
    overlap.to_csv(out/'overlap_differences.csv')
    p = parliament()
    p.to_csv(out/'parliament_2025_through_november.csv')
    comparison = p[['cases']].rename(columns={'cases':'through_november_2025'}).join(current[2025].rename('later_2025'), how='left')
    assert comparison.index[comparison.later_2025.isna()].tolist() == ['Ladakh']
    comparison['difference'] = comparison.later_2025 - comparison.through_november_2025
    comparison.to_csv(out/'2025_vintage_comparison.csv')
    # Reuse frozen pair ordering, ties and geography; only extend the outcome years.
    f = pd.read_csv(pilot.OUT/'pairs.csv')
    cases = pd.read_csv(pilot.OUT/'cases.csv', index_col=0)
    earlier = old[['2018','2019','2020']].copy()
    earlier.loc['Andhra Pradesh'] += earlier.loc['Telangana']
    cases = earlier.loc[cases.index].join(cases)
    assert cases.shape == (27,8) and not cases.isna().any().any()
    changes = np.log1p(cases).diff(axis=1).iloc[:,1:]
    gaps = pd.DataFrame({y: np.abs(changes.loc[f.a,y].to_numpy()-changes.loc[f.b,y].to_numpy()) for y in changes})
    annual = []
    for year in gaps:
        frame = f.assign(gap=gaps[year])
        annual.append({'ending_year':int(year), 'without_hops':pilot.fit(frame,False), 'with_hops':pilot.fit(frame)})
    pd.DataFrame(annual).to_csv(out/'annual_slopes.csv',index=False)
    periods = {'earlier_2018_2021':['2019','2020','2021'],
               'pilot_2021_2025':['2022','2023','2024','2025'],
               'extended_2018_2025':list(gaps),
               'extended_without_2025':list(gaps)[:-1],
               'extended_without_changes_ending_2020_2021':[y for y in gaps if y not in ['2020','2021']]}
    rows = []
    for name, years in periods.items():
        frame = f.assign(gap=gaps[years].mean(axis=1))
        deletions = [pilot.fit(frame[(frame.a != s)&(frame.b != s)]) for s in cases.index]
        rows.append({'period':name,'changes':len(years),'pairs':len(frame),
                     'without_hops':pilot.fit(frame,False),'with_hops':pilot.fit(frame),
                     'state_deletion_min':min(deletions),'state_deletion_max':max(deletions)})
    # A targeted discrepancy sensitivity, not a corrected dataset or matched annual comparison.
    modified = cases.copy()
    modified.loc['Arunachal Pradesh','2025'] = 412
    change = np.log1p(modified['2025']) - np.log1p(modified['2024'])
    altered = gaps.copy()
    altered['2025'] = np.abs(change.loc[f.a].to_numpy()-change.loc[f.b].to_numpy())
    rows.append({'period':'pilot_arunachal_2025_set_to_412_sensitivity','changes':4,'pairs':len(f),
                 'with_hops':pilot.fit(f.assign(gap=altered[periods['pilot_2021_2025']].mean(axis=1)))})
    summary = pd.DataFrame(rows)
    assert np.isclose(summary.loc[1,'with_hops'],pilot.fit(f))
    assert np.isclose(summary.loc[2,'with_hops'],np.mean([r['with_hops'] for r in annual]))
    summary.to_csv(out/'period_slopes.csv',index=False)
    cases.to_csv(out/'extended_cases.csv')
    changes.to_csv(out/'state_log_changes.csv')
    print('2021-22 matching state-years:', overlap.size)
    print('2025 negative differences:',comparison[comparison.difference<0].to_string())
    print(pd.DataFrame(annual).to_string(index=False))
    print(summary.to_string(index=False))


if __name__ == '__main__':
    main()

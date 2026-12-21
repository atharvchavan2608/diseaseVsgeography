"""Audit reporting sources without changing or refitting the migration models."""
from pathlib import Path
import hashlib
import re
import sys
import numpy as np
import pandas as pd
from pypdf import PdfReader
from bs4 import BeautifulSoup

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'surveillance_audit'))
from run_audit import current_table, pilot


def plan_rows(filename,page,state):
    text=PdfReader(D/'raw'/filename).pages[page-1].extract_text()
    rows=[]
    for line in text.splitlines():
        if re.match(r'^20(?:18|19|20|21)\s',line):
            values=list(map(int,line.split()))
            assert len(values)==(9 if state=='Uttarakhand' else 7)
            rows.append(dict(state=state,year=values[0],plan_cases=values[3],source=filename,pdf_page=page))
    assert len(rows)==4 and len({r['year'] for r in rows})==4
    return rows


def main():
    pilot.verify()
    for line in (D/'manifest.txt').read_text().splitlines():
        checksum,name=line.split()
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==checksum,name
    out=D/'results';out.mkdir(exist_ok=True)
    cases=pd.read_csv(D.parent/'surveillance_audit/results/extended_cases.csv',index_col=0)
    rows=plan_rows('uttarakhand_plan.pdf',57,'Uttarakhand')+plan_rows('himachal_plan.pdf',51,'Himachal Pradesh')
    comparison=pd.DataFrame(rows)
    comparison['pilot_cases']=[cases.loc[r.state,str(r.year)] for r in comparison.itertuples()]
    comparison['difference']=comparison.plan_cases-comparison.pilot_cases
    assert comparison.index[comparison.difference!=0].tolist()==[0,6]
    assert comparison.loc[0,'difference']==-98 and comparison.loc[6,'difference']==5
    comparison.to_csv(out/'plan_case_comparison.csv',index=False)
    soup=BeautifulSoup((D/'raw/uttarakhand_nhm.html').read_bytes(),'html.parser')
    text=soup.get_text(' ',strip=True)
    assert re.search(r'24\s+Dengue Testing Centres.*?2021.*?10\s+testing centres.*?2020',text,re.I)
    assert all(str(v) in text for v in [10622,76,738])
    pd.DataFrame([dict(state='Uttarakhand',year=2020,testing_centres=10),
                  dict(state='Uttarakhand',year=2021,testing_centres=24)]).to_csv(out/'testing_centre_counts.csv',index=False)
    # NHSRC uses fiscal-year framing around a calendar-labelled case comparison;
    # check the numeric cross-reference without treating it as a harmonized series.
    nhsrc=PdfReader(D/'raw/nhsrc_best_practices.pdf').pages[95].extract_text()
    assert '4,320 ELISA positive cases in 2023' in nhsrc and '10,622 cases in 2019' in nhsrc
    private=BeautifulSoup((D/'raw/thyrocare.html').read_bytes(),'html.parser')
    labtext=private.get_text(' ',strip=True)
    assert all(x in labtext for x in ['87,156','1,00,800','17.63%','18.48%','Rapid and ELISA','two thirds','250 samples'])
    # Every manually transcribed rate is checked against the cached publisher text.
    rates=pd.read_csv(D/'thyrocare_transcription.csv')
    assert rates.state.is_unique and len(rates)==8
    for value in rates[['positivity_2023_pct','positivity_2024_pct']].to_numpy().ravel():
        assert f'{value:g}%' in labtext or re.search(rf'{value:g}\s+%',labtext),value
    national=current_table()
    rates['reported_cases_2023']=[national.loc[s,2023] for s in rates.state]
    rates['reported_cases_2024']=[national.loc[s,2024] for s in rates.state]
    rates['case_change_pct']=100*(rates.reported_cases_2024/rates.reported_cases_2023-1)
    rates['positivity_change_pp']=rates.positivity_2024_pct-rates.positivity_2023_pct
    rates['in_project_universe']=rates.state.isin(cases.index)
    # WB's later annual coverage is incomplete; never compute a direction comparison.
    rates['case_series_comparable']=rates.state.ne('West Bengal')
    rates.loc[~rates.case_series_comparable,'case_change_pct']=np.nan
    rates.to_csv(out/'lab_surveillance_comparison.csv',index=False)
    dates={x.get('property'):x.get('content') for x in private.select('meta[property*="time"]')}
    print('Lab article dates',dates)
    print('Plan differences\n',comparison[comparison.difference!=0].to_string(index=False))
    print(rates[['state','case_change_pct','positivity_change_pp','in_project_universe']].to_string(index=False))
    print('No model refit or input replacement performed.')


if __name__=='__main__':
    main()

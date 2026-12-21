"""Recover four complete aggregate snapshots and compare with standardized data."""
from pathlib import Path
import re
import numpy as np
import pandas as pd
from pypdf import PdfReader
from audit_karnataka import D,canonical_units,verify

# IDs/names reviewed against consistent records in the standardized source.
# Source row numbers apply only to these four 2023-2024 bulletins.
IDS=[525,526,631,542,630,548,533,535,547,527,530,524,536,537,540,550,538,635,529,528,738,546,543,545,531,544,539,534,549,532,541]
FIELDS=['suspected','blood_samples','positive_igm','positive_ns1','positive_total','deaths']


def extract_snapshot(path,date):
    page=PdfReader(path).pages[0]
    text=page.extract_text()
    records={};bbmp=None;total=None
    for line in text.splitlines():
        m=re.match(r'^\s*(\d{1,2})\s+(.+?)\s+(\d+)\s',line)
        if m and 1<=int(m[1])<=31:
            number=int(m[1]);values=list(map(int,re.findall(r'\b\d+\b',line)))[-6:]
            row=dict(date=date,source_file=path.name,pdf_page=1,source_row_number=number,
                     source_label=m[2].strip(),unit='district_'+str(IDS[number-1]),**dict(zip(FIELDS,values)))
            assert number not in records or records[number]==row
            records[number]=row
    for line in page.extract_text(extraction_mode='layout').splitlines():
        if 'City (BBMP)' in line:
            bbmp=list(map(int,re.findall(r'\b\d+\b',line)))[-6:]
        elif re.match(r'^\s*Total\s',line):
            total=list(map(int,re.findall(r'\b\d+\b',line)))[-6:]
    assert set(records)==set(range(1,32)) and len(bbmp)==len(total)==6
    frame=pd.DataFrame(records.values()).sort_values('source_row_number')
    assert np.array_equal(frame[FIELDS].sum(),total),(path.name,frame[FIELDS].sum(),total)
    assert (frame.positive_igm+frame.positive_ns1==frame.positive_total).all()
    records=list(frame.to_dict('records'))+[dict(date=date,source_file=path.name,pdf_page=1,source_row_number=32,source_label='Bangaluru City (BBMP)',unit='ulb_276600',**dict(zip(FIELDS,bbmp)))]
    return records


def main():
    verify()
    files={'2023-02-14':'ictsource_20230214.pdf','2023-10-26':'ictsource_20231026.pdf',
           '2024-04-23':'ictsource_20240423.pdf','2024-04-29':'ictsource_20240429.pdf'}
    records=[r for date,name in files.items() for r in extract_snapshot(D/'raw'/name,date)]
    primary=pd.DataFrame(records)
    assert len(primary)==128 and not primary.duplicated(['date','unit']).any()
    primary.to_csv(D/'results/verified_bulletin_snapshots.csv',index=False)
    f=pd.read_csv(D/'raw/ka_dengue.csv',dtype=str,keep_default_na=False)
    f['date']=f['metadata.recordDate'].str[:10]
    f['unit']=canonical_units(f)
    for c in ['cumulative.tested','cumulative.positive.total']:
        f[c]=pd.to_numeric(f[c],errors='coerce')
    rows=[]
    for r in primary.itertuples():
        g=f[f.date.eq(r.date)&f.unit.eq(r.unit)]
        other=f[f.date.eq(r.date)&f['cumulative.tested'].eq(r.blood_samples)&f['cumulative.positive.total'].eq(r.positive_total)&f.unit.ne(r.unit)]
        status='missing_unit' if len(g)==0 else ('conflicting_unit' if len(g)>1 else ('match' if (g['cumulative.tested'].iloc[0]==r.blood_samples and g['cumulative.positive.total'].iloc[0]==r.positive_total) else 'value_mismatch'))
        rows.append(dict(date=r.date,unit=r.unit,source_label=r.source_label,source_samples=r.blood_samples,source_positive=r.positive_total,
                         csv_rows=len(g),csv_samples=g['cumulative.tested'].iloc[0] if len(g)==1 else np.nan,
                         csv_positive=g['cumulative.positive.total'].iloc[0] if len(g)==1 else np.nan,
                         status=status,matching_pair_other_units=' '.join(other.unit.unique())))
    comparison=pd.DataFrame(rows)
    # Visually checked failure and success examples protect the extraction/join audit.
    assert comparison.groupby('date').status.apply(lambda x:x.eq('match').sum()).to_dict()=={
        '2023-02-14':1,'2023-10-26':32,'2024-04-23':32,'2024-04-29':28}
    comparison.to_csv(D/'results/bulletin_comparison.csv',index=False)
    totals=primary.groupby('date')[['blood_samples','positive_total']].sum()
    totals.to_csv(D/'results/verified_snapshot_totals.csv')
    print(comparison.groupby(['date','status']).size().to_string())
    print(totals.to_string())
    print(comparison[comparison.date.eq('2024-04-29')&comparison.status.ne('match')].to_string(index=False))


if __name__=='__main__':
    main()

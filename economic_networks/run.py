"""Exploratory state-pair analysis. Run offline with python economic_networks/run.py."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from bs4 import BeautifulSoup
from openpyxl import load_workbook

D = Path(__file__).resolve().parent
RAW, OUT = D/'raw', D/'results'
YEARS = list(range(2021, 2026))
ALIASES = {'Chattisgarh':'Chhattisgarh','Uttrakhand':'Uttarakhand','Delhi':'NCT of Delhi'}

def verify():
    for line in (D/'manifest.txt').read_text().splitlines():
        expected, name = line.split()
        if hashlib.sha256((RAW/name).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Changed snapshot {name}. Review before revising manifest.')

def geography():
    table = pd.read_csv(D/'borders.csv',keep_default_na=False)
    codes = table.code.tolist()
    assert len(set(codes)) == len(codes) == 28
    dist = np.full((len(codes),len(codes)),np.inf)
    np.fill_diagonal(dist,0)
    for row in table.itertuples():
        for other in row.neighbors.split():
            i,j = codes.index(row.code),codes.index(other)
            dist[i,j] = dist[j,i] = 1
    for k in range(len(codes)):
        dist = np.minimum(dist,dist[:,[k]]+dist[[k],:])
    assert np.isfinite(dist).all()
    return pd.DataFrame(dist,index=table.state,columns=table.state)

def health():
    soup=BeautifulSoup((RAW/'dengue.html').read_bytes(),'html.parser')
    table, = [t for t in soup.select('table') if 'Karnataka' in t.text]
    rows=[[c.get_text(strip=True) for c in r.select('td,th')] for r in table.select('tr')]
    assert rows[0][2:7]==list(map(str,YEARS)) and rows[1][:10]==['C','D']*5
    values={}
    for r in rows[2:]:
        if r[0]=='Daman & Diu':r=['']+r
        if r[1]=='Ladakh':
            assert not any(x.isdigit() for x in r[2:])
            continue
        name=r[1].rstrip('*')
        name=ALIASES.get(name,name)
        assert name not in values
        values[name]=[int(x) if x.isdigit() else np.nan for x in r[2:12:2]]
    frame=pd.DataFrame(values,index=YEARS).T
    totals=frame.loc['Total']
    frame=frame.drop('Total')
    print('National reconciliation differences', (frame.sum()-totals).to_dict())
    assert np.array_equal(frame.sum(),totals)
    assert frame.isna().sum().sum()==1 and pd.isna(frame.loc['West Bengal',2025])
    frame.loc['Andhra Pradesh']+=frame.loc['Telangana']
    return frame.drop('Telangana')

def migration(names):
    book=load_workbook(RAW/'migration.xlsx',read_only=True,data_only=True)
    values={}
    lookup={n.upper():n for n in names}
    totals={}
    for row in book['D-02'].iter_rows(min_row=6,values_only=True):
        if row[2]!='000' or row[5:7]!=('Total','Total'):continue
        dest,origin=lookup.get(row[3].split(' - ')[-1].split(' (')[0].strip().upper()),row[4].strip()
        if dest not in names:continue
        if origin=='States in India beyond the state of enumeration':totals[dest]=row[7]
        if origin in names and origin!=dest:
            assert (origin,dest) not in values
            values[origin,dest]=row[7]
    book.close()
    print('Migration cells',len(values),len(totals))
    assert len(values)==len(names)*(len(names)-1)
    m=pd.Series(values).unstack().loc[names,names]
    assert m.isna().sum().sum()==len(names) and (m.sum()<=pd.Series(totals).reindex(names)).all()
    return m.fillna(0)

def pairs(cases,m,hops):
    states=cases.index
    i,j=np.triu_indices(len(states),1)
    a,b=states[i],states[j]
    changes=np.diff(np.log1p(cases.to_numpy()),axis=1)
    gap=np.abs(changes[i]-changes[j])
    links=(m+m.T).to_numpy()[i,j]
    f=pd.DataFrame(dict(a=a,b=b,migrants=links,hops=hops.to_numpy()[i,j]))
    f['log_tie']=np.log1p(links)
    for k,year in enumerate(YEARS[1:]):f[str(year)]=gap[:,k]
    f['gap']=gap.mean(axis=1)
    assert len(f)==351 and not f.isna().any().any()
    return f

def fit(f,geo=True,year=None):
    # Endpoint indicators absorb additive state effects. No independent-dyad SEs.
    names=sorted(set(f.a)|set(f.b))
    ends=np.array([((f.a==n)|(f.b==n)).astype(float) for n in names]).T
    terms=[ends,f[['log_tie']].to_numpy()]
    if geo:terms.append(pd.get_dummies(f.hops,drop_first=True,dtype=float).values)
    X=np.column_stack(terms)
    y=f.gap if year is None else f[[str(t) for t in YEARS[1:] if t!=year]].mean(axis=1)
    coef,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    assert rank==X.shape[1]
    return coef[len(names)]*np.log(2)

def main():
    verify()
    OUT.mkdir(exist_ok=True)
    g=geography()
    names=g.index.drop('West Bengal')
    c=health().loc[names]
    m=migration(names)
    f=pairs(c,m,g.loc[names,names])
    checks={'without_hops':fit(f,False),'with_hops':fit(f)}
    for n in names:checks['omit_state_'+n]=fit(f[(f.a!=n)&(f.b!=n)])
    for y in YEARS[1:]:checks['omit_change_ending_'+str(y)]=fit(f,year=y)
    for name,data in [('cases',c),('migration_origin_by_destination',m),('pairs',f),('sensitivity',pd.Series(checks,name='gap_change_per_doubling'))]:
        data.to_csv(OUT/(name+'.csv'),index=name!='pairs')
    print(f.groupby('hops').gap.agg(['mean','size']))
    print(pd.Series(checks).to_string())

if __name__=='__main__':
    main()

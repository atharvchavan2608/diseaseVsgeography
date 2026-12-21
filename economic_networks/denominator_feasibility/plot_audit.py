"""Visual source check, with numeric coercion and missing totals preserved."""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from audit_karnataka import D,verify

if __name__=='__main__':
    verify()
    f=pd.read_csv(D/'raw/ka_dengue.csv',dtype=str,keep_default_na=False)
    f['date']=pd.to_datetime(f['metadata.recordDate'],format='ISO8601',utc=True).dt.tz_localize(None)
    f=f[f.date.dt.year.eq(2023)]
    columns=['cumulative.tested','cumulative.positive.total']
    for c in columns:f[c]=pd.to_numeric(f[c],errors='coerce')
    g=f.groupby('date')[columns].agg(lambda x:x.sum(min_count=len(x)))
    fig,axes=plt.subplots(2,1,figsize=(9,6),sharex=True)
    for ax,field,label,color in zip(axes,columns,['Cumulative samples\n(CSV tested field)','Cumulative positive\nresults'],['#b45309','#2563eb']):
        ax.plot(g.index,g[field],color=color,lw=1.3,label='Standardized CSV report snapshots')
        ax.axvspan(pd.Timestamp('2023-01-01'),pd.Timestamp('2023-09-11'),color='#fef3c7',alpha=.5)
        ax.set_ylabel(label,fontsize=9);ax.spines[['top','right']].set_visible(False)
    primary=pd.read_csv(D/'results/verified_snapshot_totals.csv',parse_dates=['date'])
    primary=primary[primary.date.dt.year.eq(2023)]
    axes[0].scatter(primary.date,primary.blood_samples,s=65,marker='*',color='#111827',zorder=4,label='Verified original bulletins')
    axes[1].scatter(primary.date,primary.positive_total,s=65,marker='*',color='#111827',zorder=4)
    axes[0].annotate('Original bulletin: 6,548 samples\nCSV: zero',xy=(pd.Timestamp('2023-02-14'),6548),xytext=(pd.Timestamp('2023-03-15'),40000),arrowprops={'arrowstyle':'->','color':'#667085'},fontsize=9)
    axes[0].legend(loc='upper left',fontsize=8)
    axes[1].set_xlabel('Report date in 2023; gaps and revisions remain')
    fig.suptitle('A denominator gap in the standardized Karnataka data',x=.06,ha='left',fontsize=13)
    fig.text(.06,.015,'ARTPARK snapshot and Karnataka bulletins archived by ICTS. Reporting aggregates, not incidence.',fontsize=8)
    fig.tight_layout(rect=(0,.04,1,.95))
    fig.savefig(D/'results/denominator_gap_2023.png',dpi=160)
    plt.close(fig)

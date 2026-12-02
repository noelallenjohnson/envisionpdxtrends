"""Builds the jobs-by-industry panel. Metro = sum of its seven counties, using only county-industry cells published in every month since 2022."""
import os; _HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir("data")
import pandas as pd, glob, re
rows=[]
import os as _os
for f in sorted(glob.glob('qcew/*.csv')):
    if _os.path.getsize(f)<1000: continue
    a,y,q=re.match(r'qcew/(\w+)_(\d{4})q(\d)\.csv',f).groups()
    d=pd.read_csv(f,dtype={'industry_code':str,'area_fips':str,'disclosure_code':str},usecols=['area_fips','own_code','industry_code','agglvl_code','year','qtr','disclosure_code','qtrly_estabs','month1_emplvl','month2_emplvl','month3_emplvl','total_qtrly_wages'])
    d=d[d.own_code==5]
    d['lvl']=d.agglvl_code%10   # 1 total by own,2 domain,3 supersector,4 sector,5 3-digit,6 4-digit
    d=d[d.lvl.isin([1,4,5,6])]
    d['area']=a
    rows.append(d)
d=pd.concat(rows)
m=d.melt(id_vars=['area','industry_code','lvl','year','qtr','disclosure_code','qtrly_estabs'],value_vars=['month1_emplvl','month2_emplvl','month3_emplvl'],var_name='mm',value_name='emp')
m['month']=(m.qtr-1)*3+m.mm.str[5].astype(int)
m['date']=pd.to_datetime(dict(year=m.year,month=m.month,day=1))
m['supp']=m.disclosure_code.fillna('').eq('N')
m=m[['area','industry_code','lvl','date','emp','supp','qtrly_estabs']]
m.to_pickle('qcew_panel.pkl')
print(m.shape, m.date.min(), m.date.max())

import sys; sys.path.insert(0,_HERE)
from areas import ALL,MAP_ONLY
F2K={a[1]:a[0] for a in ALL+MAP_ONLY}
full=m[m.area.isin(F2K)].copy(); m=full[full.lvl==6].copy()
w=m[m.date>='2022-01-01']; ok=w[~w.supp&w.emp.notna()].groupby(['area','industry_code']).date.nunique(); keep=set(ok[ok==w.date.nunique()].index)
m['keep']=[(a,c) in keep for a,c in zip(m.area,m.industry_code)]
b=m[(m.keep|(m.date<'2022-01-01'))&~m.supp&m.emp.notna()]
# remainders: jobs in a three-digit industry (or sector) not covered by published four-digit detail, counted at the coarser level
SECP={'31-33':['31','32','33'],'44-45':['44','45'],'48-49':['48','49']}
def balanced(df):
    w=df[df.date>='2022-01-01']; ok=w[~w.supp&w.emp.notna()].groupby(['area','industry_code']).date.nunique(); return set(ok[ok==w.date.nunique()].index)
k5=balanced(full[full.lvl==5]); k4=balanced(full[full.lvl==4]); extra=[]
for a in sorted(set(full.area)):
    if a=='US000': continue
    b6=b[b.area==a].pivot_table(index='date',columns='industry_code',values='emp',aggfunc='sum')
    f5=full[(full.area==a)&(full.lvl==5)&~full.supp].pivot_table(index='date',columns='industry_code',values='emp',aggfunc='sum')
    f4a=full[(full.area==a)&(full.lvl==4)&~full.supp].pivot_table(index='date',columns='industry_code',values='emp',aggfunc='sum')
    cov3={}
    c3s=sorted(set(c[:3] for c in b6.columns)|set(c for (ar,c) in k5 if ar==a))
    for c3 in c3s:
        kids=b6[[c for c in b6.columns if c[:3]==c3]].sum(axis=1) if any(c[:3]==c3 for c in b6.columns) else 0
        if (a,c3) in k5 and c3 in f5.columns:
            rem=(f5[c3]-kids).clip(lower=0)
            if rem.loc['2022-01-01':].mean()>=1: extra.append(pd.DataFrame({'area':a,'industry_code':c3+'R','lvl':6,'date':rem.index,'emp':rem.values}))
            cov3[c3]=f5[c3]
        else: cov3[c3]=kids
    for sc,_ in [(c,0) for (ar,c) in k4 if ar==a]:
        if sc not in f4a.columns: continue
        pre=SECP.get(sc,[sc]); tot=sum((v for c3,v in cov3.items() if c3[:2] in pre and not isinstance(v,int)),0)
        rem=(f4a[sc]-tot).clip(lower=0) if not isinstance(tot,int) else f4a[sc]
        if rem.loc['2022-01-01':].mean()>=1: extra.append(pd.DataFrame({'area':a,'industry_code':pre[0]+'RR','lvl':6,'date':rem.index,'emp':rem.values}))
if extra: b=pd.concat([b[['area','industry_code','lvl','date','emp']]]+extra)
f4=full[(full.lvl==4)&~full.supp&full.emp.notna()]; f1=full[full.lvl==1]
o=pd.concat([b[['area','industry_code','lvl','date','emp']],f4[['area','industry_code','lvl','date','emp']],f1[['area','industry_code','lvl','date','emp']]])
o['area']=o.area.map(F2K); o.to_pickle('panel.pkl')
last=o.date.max(); cov=(o[(o.lvl==6)&(o.date==last)].groupby('area').emp.sum()/o[(o.lvl==1)&(o.date==last)].groupby('area').emp.sum()).round(3)
cov.to_json('coverage.json'); print(cov.to_dict())

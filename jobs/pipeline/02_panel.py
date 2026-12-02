"""Builds the jobs-by-industry panel. Metro = sum of its seven counties, using only county-industry cells published in every month since 2022."""
import os; os.chdir("data")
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

m=m[m.lvl==6]; full=pd.read_pickle('qcew_panel.pkl')
msa=['41005','41009','41051','41067','41071','53011','53059']
w=m[m.date>='2022-01-01']; ok=w[~w.supp&w.emp.notna()].groupby(['area','industry_code']).date.nunique(); keep=set(ok[ok==w.date.nunique()].index)
m['keep']=[(a,c) in keep for a,c in zip(m.area,m.industry_code)]
b=m[(m.keep|(m.date<'2022-01-01'))&~m.supp&m.emp.notna()]
g=b[b.area.isin(msa)].groupby(['industry_code','lvl','date'],as_index=False).emp.sum(); g['area']='MSA'
o=pd.concat([b[b.area.isin(['US000','41000','41051'])][['area','industry_code','lvl','date','emp']],g[['area','industry_code','lvl','date','emp']]])
f4=full[(full.lvl==4)&~full.supp&full.area.isin(['US000','41000','41051'])][['area','industry_code','lvl','date','emp']]
o=pd.concat([o,f4]); o['area']=o.area.map({'US000':'US','41000':'OR','41051':'MULT','MSA':'MSA'}); o.to_pickle('panel.pkl'); print(o.groupby(['area','lvl']).size().unstack())

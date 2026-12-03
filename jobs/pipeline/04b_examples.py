"""Typical jobs in each industry: the most common occupations among people working in it (CPS), for the fine print on the page."""
import os; os.chdir("data")
import pandas as pd, re, pickle
fr=[]
for fn in open('cps_files.txt').read().split():
    h=pd.read_csv(fn,nrows=0).columns
    cols=[c for c in h if c.upper() in ('PEMLR','PWCMPWGT','PEIO1ICD','PEIO1OCD','PTIO1OCD')]
    x=pd.read_csv(fn,usecols=cols); x.columns=[c.upper() for c in x.columns]; fr.append(x.rename(columns={'PTIO1OCD':'PEIO1OCD'}))
x=pd.concat(fr); x=x[x.PEMLR.isin([1,2])&(x.PEIO1ICD>0)&(x.PEIO1OCD>0)&(x.PWCMPWGT>0)]
oc=pd.read_csv('cps_occupation_codes.csv',dtype=str); oc.columns=['row','code','soc','desc']; oc=oc[oc.row=='detail']
title=dict(zip(oc.code.astype(int),oc.desc.str.strip()))
tab=x.groupby(['PEIO1ICD','PEIO1OCD']).PWCMPWGT.sum()
ic=pd.read_csv('cps_industry_codes.csv',dtype=str); ic.columns=['row','desc','code','naics','nb']; ic=ic[ic.row.isin(['detail','sector'])]
ic=ic[ic.code.notna()&ic.code.str.strip().str.fullmatch(r'\d+')]
pref={}
for r in ic.itertuples():
    if pd.isna(r.naics): continue
    for tok in re.split(r'[,;]',r.naics):
        tok=re.sub(r'[^0-9]','',tok.strip().split(' ')[0])
        if 2<=len(tok)<=6: pref.setdefault(tok,[]).append(int(r.code))
pickle.dump(dict(tab=tab,title=title,pref=pref),open('examples.pkl','wb')); print('industries',len(pref),'pairs',len(tab))

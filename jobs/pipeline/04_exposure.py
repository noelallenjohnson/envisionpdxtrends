"""Industry AI-exposure scores: Eloundou et al. occupational exposure (GPT-4 beta), averaged over workers in each industry (CPS)."""
import os; os.chdir("data")
import pandas as pd, numpy as np, re, pickle
# occupation exposure: Eloundou et al. (2023), GPT-4-rated beta, averaged to 6-digit SOC
e=pd.read_csv('occ_level.csv'); e['soc']=e['O*NET-SOC Code'].str[:7]
beta=e.groupby('soc').dv_rating_beta.mean()
oc=pd.read_csv('cps_occupation_codes.csv',dtype=str); oc.columns=['row','code','soc','desc']; oc=oc[oc.row=='detail']
def occ_beta(s):
    s=str(s).strip()
    if s in beta.index: return beta[s]
    pat='^'+re.sub(r'[XY]','.',s.replace('0000','....'))+'$'
    # widen: 11-10XX -> 11-10.. ; 13-20YY etc
    m=beta[beta.index.str.match(pat)]
    if len(m): return m.mean()
    for k in (6,5,4):
        m=beta[beta.index.str.startswith(s[:k])]
        if len(m): return m.mean()
    return np.nan
oc['beta']=oc.soc.map(occ_beta); print('occ codes',len(oc),'unscored',oc.beta.isna().sum())
ob=dict(zip(oc.code.astype(int),oc.beta))
fr=[]
for fn in open('cps_files.txt').read().split():
    h=pd.read_csv(fn,nrows=0).columns
    cols=[c for c in h if c.upper() in ('PEMLR','PWCMPWGT','PEIO1ICD','PEIO1OCD','PTIO1OCD','PRTAGE','PEIO1COW','GESTFIPS')]
    x=pd.read_csv(fn,usecols=cols); x.columns=[c.upper() for c in x.columns]; x=x.rename(columns={'PTIO1OCD':'PEIO1OCD'}); fr.append(x)
x=pd.concat(fr); x=x[x.PEMLR.isin([1,2])&(x.PEIO1ICD>0)&(x.PEIO1OCD>0)&(x.PWCMPWGT>0)]
x['beta']=x.PEIO1OCD.map(ob); print('employed obs',len(x),'beta missing wt share',round(x[x.beta.isna()].PWCMPWGT.sum()/x.PWCMPWGT.sum(),4))
x=x[x.beta.notna()]
x['wb']=x.beta*x.PWCMPWGT
gi=x.groupby('PEIO1ICD').agg(w=('PWCMPWGT','sum'),wb=('wb','sum'),n=('beta','size')); gi['beta']=gi.wb/gi.w
ic=pd.read_csv('cps_industry_codes.csv',dtype=str); ic.columns=['row','desc','code','naics','nb']; ic=ic[ic.row.isin(['detail','sector'])]
ic=ic[ic.code.notna()&ic.code.str.strip().str.fullmatch(r'\d+')]; ic['code']=ic.code.astype(int); ic=ic.merge(gi[['beta','n']],left_on='code',right_index=True,how='left')
print('industries',len(ic),'with data',ic.beta.notna().sum(),'median n',ic.n.median())
# NAICS prefix -> beta (most specific prefix wins)
pref={}
for r in ic.itertuples():
    if pd.isna(r.beta) or pd.isna(r.naics): continue
    for tok in re.split(r'[,;]',r.naics):
        tok=tok.strip().split(' ')[0]
        tok=re.sub(r'[^0-9]','',tok)
        if 2<=len(tok)<=6: pref.setdefault(tok,[]).append((r.beta,r.n,r.desc))
pref={k:(float(np.average([b for b,n,_ in v],weights=[n for b,n,_ in v])),v[0][2]) for k,v in pref.items()}
pickle.dump(dict(pref=pref,ic=ic,ob=ob),open('eloundou_ind.pkl','wb'))

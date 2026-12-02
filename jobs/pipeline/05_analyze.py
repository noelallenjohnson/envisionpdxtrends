"""Classifies industries into exposure groups and links local job structure to current payroll signals."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from areas import KEYS,CES_SRC; os.chdir("data")
import pandas as pd, numpy as np, json, pickle, warnings
warnings.filterwarnings('ignore')
AREAS=KEYS
p=pd.read_pickle('panel.pkl'); p=p[p.emp.notna()]
# ---------- exposure scores: Eloundou et al. occupational exposure (GPT-4 beta), rolled up to industries with CPS Aug-Oct 2026 ----------
EL=pickle.load(open('eloundou_ind.pkl','rb')); pref={k:v[0] for k,v in EL['pref'].items()}
new3={'449':['442','443'],'455':['452'],'456':['446'],'457':['447'],'458':['448'],'459':['451','453'],'513':['511'],'516':['515']}
new4={'5132':['5112'],'5131':['5111','51111'],'5162':['5191'],'5161':['515'],'5192':['5191'],'5178':['5179'],'5171':['5171','5173'],'5121':['5121'],'5122':['5122']}
def score(c):
    if c.endswith('RR'):
        pre={'31':['31','32','33'],'44':['44','45'],'48':['48','49']}.get(c[:2],[c[:2]]); m=[v for k,v in pref.items() if k[:2] in pre]
        return (float(np.mean(m)),'sector remainder') if m else (np.nan,'none')
    if c.endswith('R'): c=c[:3]+'x'
    for k in [c]+new4.get(c,[]):
        if k in pref: return pref[k],'4-digit'
    m=[v for k,v in pref.items() if k.startswith(c)]
    if m: return float(np.mean(m)),'4-digit (from parts)'
    for k in [c[:3]]+new3.get(c[:3],[]):
        if k in pref: return pref[k],'3-digit'
    m=[v for k,v in pref.items() if k[:3] in [c[:3]]+new3.get(c[:3],[])]
    if m: return float(np.mean(m)),'3-digit (from parts)'
    if c[:2] in pref: return pref[c[:2]],'sector'
    m=[v for k,v in pref.items() if k[:2]==c[:2]]
    if m: return float(np.mean(m)),'sector (from parts)'
    return np.nan,'none'
d=p[p.lvl==6].copy()
codes=sorted(d.industry_code.unique())
sc={c:score(c) for c in codes}
d['x']=d.industry_code.map(lambda c:sc[c][0])
print('unscored emp share US 2026-06:', round(d[(d.area=='US')&(d.date=='2026-06-01')&d.x.isna()].emp.sum()/d[(d.area=='US')&(d.date=='2026-06-01')].emp.sum(),4))
d=d[d.x.notna()]
# quintile thresholds: US employment-weighted, 12 months ending Nov 2022
b=d[(d.area=='US')&(d.date>'2021-11-01')&(d.date<='2022-11-01')].groupby('industry_code').agg(emp=('emp','mean'),x=('x','first')).sort_values('x')
b['cum']=b.emp.cumsum()/b.emp.sum()
cut={q:float(b[b.cum>=q].x.iloc[0]) for q in (0.2,0.4,0.6,0.8)}
def grp(x): return 'High' if x>=cut[0.8] else ('Mid' if x>=cut[0.6] else 'Lower')
d['g']=d.x.map(grp)
print('cuts',cut, b.groupby(b.x.map(grp)).emp.sum().div(b.emp.sum()).round(3).to_dict())
G=d.groupby(['area','g','date']).emp.sum().unstack('g').sort_index()
tot=d.groupby(['area','date']).emp.sum()
# ---------- CES real-time inputs ----------
parts=pickle.load(open('ces_parts.pkl','rb')); rows=[r for v in parts.values() for r in v]
c1=pd.DataFrame(rows,columns=['grp','sid','year','month','val','fn'])
ces=c1; ces['date']=pd.to_datetime(dict(year=ces.year,month=ces.month,day=1))
ces=ces.dropna(subset=['val']).pivot_table(index='date',columns='sid',values='val').sort_index()
CES_LAST=ces.index.max(); print('CES through',CES_LAST.date(), ces.shape)
def ser(area,code):
    sid={'US':'CEU'+code+'01','OR':'SMU4100000'+code+'01','MSA':'SMU4138900'+code+'01'}[area]
    return sid if sid in ces.columns and ces[sid].notna().sum()>80 and pd.notna(ces[sid].iloc[-1]) else None
DUR={'321','327','331','332','333','334','335','336','337','339'}
def ces_for(area,c):
    """most specific available CES series for a 4-digit NAICS code in an area"""
    s2,s3=c[:2],c[:3]; cand=[]
    if area=='US':
        det={'512':'50512000','513':'50513000','516':'50516000','517':'50517000','518':'50518000','519':'50519000','5411':'60541100','5412':'60541200','5413':'60541300','5415':'60541500','5416':'60541600','5417':'60541700','5418':'60541800','5419':'60541900','5611':'60561100','5613':'60561300','5614':'60561400','5616':'60561600','5617':'60561700','522':'55522000','523':'55523000','524':'55524000','621':'65621000','622':'65622000','623':'65623000'}
        if c in det: cand.append(det[c])
        if s3 in det: cand.append(det[s3])
    m={'21':['10000000','15000000'],'23':['20000000','15000000'],'42':['41420000','41000000'],'44':['42000000'],'45':['42000000'],'48':['43000000'],'49':['43000000'],'22':['44220000','43000000'],
       '51':['50000000'],'52':['55520000','55000000'],'53':['55530000','55000000'],'54':['60540000','60000000'],'55':['60550000','60000000'],'56':['60560000','60000000'],
       '61':['65610000','65000000'],'62':['65620000','65000000'],'71':['70710000','70000000'],'72':['70720000','70000000'],'81':['80000000']}
    if s2 in ('31','32','33'): cand+=['31000000' if s3 in DUR else '32000000','30000000']
    cand+=m.get(s2,[])+['05000000']
    for k in cand:
        s=ser(area,k)
        if s: return s
    return None
# ---------- group-level bridge: local structure x CES sector signals ----------
def yoy(s): return s/s.shift(12)-1
QLAST=G.index.get_level_values('date').max()
res={}
for A in AREAS:
    src=CES_SRC[A]
    da=d[d.area==A]
    w=da.assign(sid=da.industry_code.map(lambda c:ces_for(src,c)))
    W=w.groupby(['g','sid','date']).emp.sum()
    cy=ces.apply(yoy)
    meas=G.loc[A].apply(yoy)                       # measured yoy by group (QCEW)
    months=pd.date_range('2020-01-01',CES_LAST,freq='MS')
    bridge=pd.DataFrame(index=months,columns=['High','Mid','Lower'],dtype=float)
    for g in ['High','Mid','Lower']:
        for t in months:
            t0=min(t-pd.DateOffset(months=12),QLAST)
            try: ww=W.loc[g].xs(t0,level='date')
            except KeyError: continue
            ww=ww/ww.sum()
            bridge.loc[t,g]=float((ww*cy.loc[t,ww.index]).sum())
    res[A]=dict(meas=meas,bridge=bridge)
pickle.dump(dict(G=G,tot=tot,res=res,cut=cut,sc=sc,d=d,ces=ces,CES_LAST=CES_LAST,QLAST=QLAST),open('stage1.pkl','wb'))
print('areas done',len(res))

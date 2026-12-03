"""Business AI adoption (Census BTOS) and the sector comparison; writes data/jobs_data.json."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from areas import KEYS,COUNTIES; os.chdir("data")
import pandas as pd, numpy as np, json, pickle, warnings, re
warnings.filterwarnings('ignore')
out=pickle.load(open('stage2.pkl','rb')); S=pickle.load(open('stage1.pkl','rb')); G=S['G']
f=lambda x,n=2: None if (x is None or pd.isna(x)) else round(float(x),n)
pct=lambda v: (float(str(v).replace('%','')) if str(v).replace('%','').replace('.','',1).isdigit() else None)
# curved alternative path for the relative index (descriptive only)
for A,a in out['areas'].items():
    rel=pd.Series({pd.Timestamp(p['d']+'-01'):p['v'] for p in a['rel']}); lr=np.log(rel).iloc[-36:]
    co=np.polyfit(np.arange(36),lr.values,2); H=np.arange(1,25); pr=np.polyval(co,35+H)-np.polyval(co,35)+lr.iloc[-1]
    a['proj_curve']=[f(np.exp(v)) for v in pr]
    a['shape']=('flattening' if a['curv']>0 else 'steepening') if abs(a['curv'])>3*a['curv_se'] else 'no clear curve'
# ---- BTOS adoption ----
dts=pd.read_excel('btos_nat.xlsx',sheet_name='Collection and Reference Dates'); dts=dts.dropna(subset=['Smpdt'])
dmap={str(int(r.Smpdt)):pd.Timestamp(r['Col End']) for _,r in dts.iterrows()}
def series(df,se,q):
    r=df[(df['Question ID']==q)&(df.Answer=='Yes')].iloc[0]; s=se[(se['Question ID']==q)&(se.Answer=='Yes')].iloc[0]
    o=[]
    for c in df.columns:
        if str(c).isdigit() and str(c) in dmap and pct(r[c]) is not None:
            o.append(dict(d=str(dmap[str(c)])[:10],v=pct(r[c]),se=pct(s[c])))
    return sorted(o,key=lambda x:x['d'])
n=pd.read_excel('btos_nat.xlsx',sheet_name='Response Estimates'); nse=pd.read_excel('btos_nat.xlsx',sheet_name='Response Standard Errors')
st=pd.read_excel('btos_state.xlsx',sheet_name='Response Estimates'); sse=pd.read_excel('btos_state.xlsx',sheet_name='Response Standard Errors')
o=st[st.State=='OR']; ose=sse[sse.State=='OR']
bt=dict(us_now=series(n,nse,7),us_next=series(n,nse,28),or_now=series(o,ose,7),or_next=series(o,ose,28))
def ans(df,q,col):
    x=df[df['Question ID']==q]; return {r.Answer:pct(r[col]) for _,r in x.iterrows()}
latest=[c for c in n.columns if str(c).isdigit()][0]
bt['headcount']=ans(n,9,latest); bt['hiring']=ans(n,10,latest); bt['latest']=str(dmap[str(latest)])[:10]
sec=pd.read_excel('btos_sector.xlsx',sheet_name='Response Estimates'); x=sec[(sec['Question ID']==7)&(sec.Answer=='Yes')]
cols=[c for c in sec.columns if str(c).isdigit()][:3]
SN={'21':'Mining','22':'Utilities','23':'Construction','31':'Manufacturing','42':'Wholesale trade','44':'Retail trade','48':'Transportation and warehousing','51':'Information','52':'Finance and insurance','53':'Real estate, rental and leasing','54':'Professional, scientific and technical services','56':'Administrative and support services','61':'Educational services (private)','62':'Health care and social assistance','71':'Arts, entertainment and recreation','72':'Accommodation and food services','81':'Other services'}
Q={'31':'31-33','44':'44-45','48':'48-49'}
p=pd.read_pickle('panel.pkl'); p4=p[p.lvl==4]
QLAST=pd.Timestamp(out['meta']['qlast']+'-01')
ces=S['ces']; CL=S['CES_LAST']
PRE={'US':'CEU','OR':'SMU4100000','MSA':'SMU4138900'}
CAND={'21':['10000000'],'22':['44220000'],'23':['20000000'],'31':['30000000','31000000+32000000'],'42':['41420000','41000000'],'44':['42000000'],'48':['43000000'],'51':['50000000'],'52':['55520000'],'53':['55530000'],'54':['60540000'],'56':['60560000'],'61':['65610000'],'62':['65620000'],'71':['70710000'],'72':['70720000'],'81':['80000000']}
def cser(A,s):
    for c in CAND[s]:
        ids=[PRE[A]+k+'01' for k in c.split('+')]
        if all(i in ces.columns and pd.notna(ces[i].iloc[-1]) and ces[i].notna().sum()>80 for i in ids): return ces[ids].sum(axis=1)
    return None
sect=[]
for _,r in x.iterrows():
    s=str(r.Sector)
    if s not in SN: continue
    v=[pct(r[c]) for c in cols]; v=[k for k in v if k is not None]
    if not v: continue
    row=dict(s=s,n=SN[s],adopt=f(np.mean(v),1))
    for A in ['US','OR']:
        e=cser(A,s)
        if e is None: row[A]=None; row[A+'_w']=None; continue
        y=(e/e.shift(12)-1)*100; row[A]=f(y.iloc[-6:].mean(),2); row[A+'_w']=f(e.iloc[-1],1)
    for A in [c[0] for c in COUNTIES]:
        e=p4[(p4.area==A)&(p4.industry_code==Q.get(s,s))].set_index('date').emp.sort_index()
        if len(e)<60 or QLAST not in e.index or e.loc[QLAST]<=0: row[A]=None; row[A+'_w']=None; continue
        y=(e/e.shift(12)-1)*100; row[A]=f(y.loc[:QLAST].iloc[-6:].mean(),2); row[A+'_w']=f(e.loc[QLAST],0)
    sect.append(row)
sd=pd.DataFrame(sect); bt['sectors']=sect; bt['corr']={}
for A in KEYS:
    z=sd.dropna(subset=[A]); w=z[A+'_w']; mx=np.average(z.adopt,weights=w); my=np.average(z[A],weights=w)
    cov=np.average((z.adopt-mx)*(z[A]-my),weights=w); r=cov/np.sqrt(np.average((z.adopt-mx)**2,weights=w)*np.average((z[A]-my)**2,weights=w))
    slope=cov/np.average((z.adopt-mx)**2,weights=w)
    bt['corr'][A]=dict(r=f(r,2),slope=f(slope*10,2),n=int(len(z)))
# national relation between a sector's AI adoption and its job growth (weighted by jobs), with its standard error
z=sd.dropna(subset=['US']); w=z['US_w'].values; X=z.adopt.values; Y=z['US'].values
mx=np.average(X,weights=w); my=np.average(Y,weights=w); sxx=np.average((X-mx)**2,weights=w); b=np.average((X-mx)*(Y-my),weights=w)/sxx
resid=Y-(my+b*(X-mx)); n=len(z); se=float(np.sqrt(np.average(resid**2,weights=w)*n/(n-2)/(sxx*n)))
bt['scen']=dict(b=f(b,4),se=f(se,4),n=int(n),now=bt['us_now'][-1]['v'])
# each sector's own record: over the months the survey covers, how its job growth (relative to all private jobs) moved as its own adoption rose
_x=sec[(sec['Question ID']==7)&(sec.Answer=='Yes')]; _cols=[c for c in sec.columns if str(c).isdigit() and str(c) in dmap]
_tot=ces['CEU0500000001']; _ty=(_tot/_tot.shift(12)-1)*100; own={}
for _,r in _x.iterrows():
    s_=str(r.Sector)
    if s_ not in CAND: continue
    e=cser('US',s_)
    if e is None: continue
    a_=pd.Series({dmap[str(c)]:pct(r[c]) for c in _cols}).dropna().sort_index()
    if len(a_)<8: continue
    am=a_.groupby(a_.index.to_period('M')).mean(); am.index=am.index.to_timestamp()
    y=((e/e.shift(12)-1)*100-_ty).reindex(am.index).dropna(); am=am.reindex(y.index); n=len(y)
    if n<8: continue
    X=am.values-am.mean(); sxx=(X**2).sum()
    if sxx<=0: continue
    b_=(X*(y.values-y.mean())).sum()/sxx; res=y.values-y.mean()-b_*X
    own[s_]=dict(b=float(b_),se=float(np.sqrt((res**2).sum()/(n-2)/sxx)*np.sqrt(3)),n=int(n))   # error widened for month-to-month persistence
if own:
    _b=np.array([v['b'] for v in own.values()]); _se=np.array([v['se'] for v in own.values()]); _w=1/_se**2
    pool=float((_w*_b).sum()/_w.sum()); tau2=max(1e-6,float(((_b-pool)**2).mean()-(_se**2).mean()))
    for k_,v in own.items():       # thin records are pulled toward the all-sector average
        v['bs']=(tau2*v['b']+v['se']**2*pool)/(tau2+v['se']**2); v['ses']=float(np.sqrt(1/(1/v['se']**2+1/tau2)))
    for row in bt['sectors']:
        o=own.get(row['s'])
        if o: row['b']=f(o['bs'],4); row['bse']=f(o['ses'],4); row['bn']=o['n']
    bt['scen']['pool_time']=f(pool,4); bt['scen']['months']=int(max(v['n'] for v in own.values()))
out['btos']=bt
out['map']=json.load(open('map.json')) if os.path.exists('map.json') else None
# typical jobs for each industry shown (most common occupations among its workers)
if os.path.exists('examples.pkl'):
    EX=pickle.load(open('examples.pkl','rb')); _new3={'449':['442','443'],'455':['452'],'456':['446'],'457':['447'],'458':['448'],'459':['451','453'],'513':['511'],'516':['515']}
    _new4={'5132':['5112'],'5131':['5111','51111'],'5162':['5191'],'5161':['515'],'5192':['5191'],'5178':['5179'],'5171':['5171','5173']}
    def _inds(c):
        P=EX['pref']
        if c.endswith('RR'):
            pre={'31':['31','32','33'],'44':['44','45'],'48':['48','49']}.get(c[:2],[c[:2]]); return [i for k,v in P.items() if k[:2] in pre for i in v]
        if c.endswith('R'): c=c[:3]
        for k in [c]+_new4.get(c,[]):
            if k in P: return P[k]
        m=[i for k,v in P.items() if k.startswith(c) for i in v]
        if m: return m
        for k in [c[:3]]+_new3.get(c[:3],[]):
            if k in P: return P[k]
        return [i for k,v in P.items() if k[:3]==c[:3] for i in v] or [i for k,v in P.items() if k[:2]==c[:2] for i in v]
    def _ex(c):
        ids=sorted(set(_inds(c)))
        if not ids: return None
        t=EX['tab'][EX['tab'].index.get_level_values(0).isin(ids)].groupby(level=1).sum().sort_values(ascending=False)
        names=[]
        for o in t.index:
            n=EX['title'].get(o,'').strip()
            if not n or n.lower().startswith('other ') or 'all other' in n.lower() or 'miscellaneous' in n.lower(): continue
            n={'Bookkeeping, accounting, and auditing clerks':'Bookkeeping and accounting clerks','Lawyers, and judges, magistrates, and other judicial workers':'Lawyers'}.get(n,n)
            n=re.split(r',? except ',n)[0]
            n=re.sub(r', (hand|general)$','',n)
            if len(n)>44:
                n=n.split(',')[0]
                if len(n.split())==1: continue          # a one-word fragment of a long title says nothing
            n={'Laborers and freight':'Freight and stock movers'}.get(n,n)
            n=n[0].lower()+n[1:]
            if n not in names: names.append(n)
            if len(names)==5: break
        return ', '.join(names)
    for a in out['areas'].values():
        for r in a['inds']: r['ex']=_ex(r['c'])
out['age']=json.load(open('age.json')) if os.path.exists('age.json') else {}
from areas import COUNTIES as _C, GROUP as _G
out['meta']['counties']=[c[0] for c in _C]; out['meta']['groups']=[[g,[c[0] for c in _C if c[3]==g]] for g in dict.fromkeys(c[3] for c in _C)]
print(bt['corr']); print(bt['headcount'],bt['hiring'],bt['latest'])
print('US adoption first/last',bt['us_now'][0],bt['us_now'][-1],'OR',bt['or_now'][0],bt['or_now'][-1], bt['or_next'][-1], bt['us_next'][-1])
print({A:(a['shape'],a['curv'],a['proj_curve'][11],a['proj_curve'][23]) for A,a in out['areas'].items()})
import datetime; out['meta']['generated']=str(datetime.date.today())
json.dump(out,open('jobs_data.json','w'),separators=(',',':'))
import os; print(os.path.getsize('jobs_data.json'))

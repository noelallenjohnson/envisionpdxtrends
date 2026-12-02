"""Stanford-style young-worker view: jobs held by ages 22 to 24 in AI-exposed versus other industries, by county.
Census Quarterly Workforce Indicators, three-digit industries, private ownership. Measured only; no estimate or projection."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from areas import ALL; os.chdir("data")
import pandas as pd, numpy as np, json, pickle
S=pickle.load(open('stage1.pkl','rb')); d=S['d']
# three-digit industries are AI-exposed when most of their national jobs are in the most-exposed fifth
b=d[(d.area=='US')&(d.date>'2021-11-01')&(d.date<='2022-11-01')].groupby(['industry_code','g']).emp.mean().reset_index(); b['c3']=b.industry_code.str[:3]
t=b.pivot_table(index='c3',columns='g',values='emp',aggfunc='sum').fillna(0); hi3=set(t.index[t.High/t.sum(axis=1)>=0.5])
F2K={a[1]:a[0] for a in ALL}; F2K['41']='OR'
def load(fn,geos):
    out=[]
    for ch in pd.read_csv(fn,dtype={'geography':str,'industry':str},usecols=['geography','industry','sex','agegrp','year','quarter','Emp','sEmp'],chunksize=2_000_000):
        ch=ch[(ch.sex==0)&ch.agegrp.isin(['A00','A03'])&(ch.year>=2021)&ch.geography.isin(geos)&(ch.industry.str.len()==3)]
        out.append(ch)
    return pd.concat(out)
q=pd.concat([load('qwi/or_gc_n3.csv.gz',[f for f in F2K if len(f)==5 and f.startswith('41')]),load('qwi/wa_gc_n3.csv.gz',['53011']),load('qwi/or_gs_n3.csv.gz',['41'])])
q['area']=q.geography.map(F2K); q['t']=q.year*4+q.quarter-1; q=q[q.sEmp.isin([1,9])&q.Emp.notna()]
q['g']=np.where(q.industry.isin(hi3),'High','Rest')
res={}
for A,x in q.groupby('area'):
    o={}
    for ag,lab in (('A03','y'),('A00','a')):
        z=x[x.agegrp==ag]; T=sorted(z.t.unique()); T=[k for k in T if k>=2021*4+3]
        pv=z[z.t.isin(T)].pivot_table(index='t',columns='industry',values='Emp',aggfunc='sum'); pv=pv.loc[:,pv.notna().all()]      # industries present in every quarter
        gs=pd.DataFrame({'High':pv[[c for c in pv.columns if c in hi3]].sum(axis=1),'Rest':pv[[c for c in pv.columns if c not in hi3]].sum(axis=1)}).rolling(4).mean().dropna()
        base=2022*4+3
        if base not in gs.index or gs.loc[base,'High']<=0: continue
        idx=gs/gs.loc[base]*100
        o[lab]=dict(q=[f"{k//4}-Q{k%4+1}" for k in idx.index],H=[round(v,2) for v in idx.High],R=[round(v,2) for v in idx.Rest],nH=int(round(gs.High.iloc[-1])),nR=int(round(gs.Rest.iloc[-1])))
    if 'y' in o: res[A]=o
json.dump(res,open('age.json','w'),separators=(',',':'))
for A,o in res.items(): print(A,o['y']['q'][-1],'young AI-exposed jobs',o['y']['nH'],'index',o['y']['H'][-1],'| young other',o['y']['R'][-1],'| all ages',o['a']['H'][-1],o['a']['R'][-1])

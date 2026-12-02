"""Map layer: for every Oregon county and Clark County, jobs in AI-exposed industries relative to all other jobs (November 2022 = 100), quarterly."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from areas import ALL,MAP_ONLY; os.chdir("data")
import pandas as pd, numpy as np, json, pickle
S=pickle.load(open('stage1.pkl','rb')); G=S['G']; QLAST=S['QLAST']; out2=pickle.load(open('stage2.pkl','rb'))
BASE=pd.Timestamp('2022-11-01'); geo=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pipeline','oregon_counties.json'))) if False else json.load(open(os.path.join(sys.path[0],'oregon_counties.json')))
dates=[t for t in pd.date_range(BASE,QLAST,freq='MS') if t.month%3==2 or t==QLAST]
res={}
for key,fips,name,grp,_ in ALL+MAP_ONLY:
    if fips not in geo: continue
    try: g=G.loc[key].copy()
    except KeyError: res[fips]=dict(name=name,key=None,ok=False,v=None); continue
    g['Rest']=g.get('Mid',0)+g.get('Lower',0); L=g[['High','Rest']].rolling(12).mean()
    ok=BASE in L.index and pd.notna(L.High.get(BASE)) and L.High.loc[BASE]>=150 and L.Rest.loc[BASE]>0 and L.loc[dates].notna().all().all()
    if not ok: res[fips]=dict(name=name,key=key if grp!='Map only' else None,ok=False,v=None); continue
    rel=(L.High/L.Rest); rel=rel/rel.loc[BASE]*100
    v=[round(float(rel.loc[t])-100,1) for t in dates]; d=[str(t)[:7] for t in dates]
    if grp!='Map only' and key in out2['areas']:
        last=out2['areas'][key]['rel'][-1]
        if last['d']>d[-1]: v=v+[round(last['v']-100,1)]
    res[fips]=dict(name=name,key=key if grp!='Map only' else None,ok=True,v=v,jobs=int(L.High.loc[QLAST]))
d=[str(t)[:7] for t in dates]; ceslast=out2['meta']['ceslast']
if ceslast>d[-1]:
    d=d+[ceslast]
    for r in res.values():
        if r['ok'] and len(r['v'])<len(d): r['v'].append(r['v'][-1])     # map-only counties: hold the last measured value
json.dump(dict(dates=d,measured=len(dates),counties=res,geo={k:v['pts'] for k,v in geo.items()}),open('map.json','w'),separators=(',',':'))
print('map counties shown',sum(r['ok'] for r in res.values()),'of',len(res)); print({r['name'][:10]:r['v'][-1] for r in res.values() if r['ok']})

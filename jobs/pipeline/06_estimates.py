"""Current estimate with back-tested tuning, projection with back-tested ranges, mix-shift index, industry detail."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from areas import KEYS,NAME,GROUP; os.chdir("data")
import pandas as pd, numpy as np, json, pickle, warnings
warnings.filterwarnings('ignore')
S=pickle.load(open('stage1.pkl','rb')); G=S['G']; res=S['res']; d=S['d']; sc=S['sc']; ces=S['ces']; CES_LAST=S['CES_LAST']; QLAST=S['QLAST']
AREAS=KEYS; COV=json.load(open('coverage.json'))
BASE=pd.Timestamp('2022-11-01'); f=lambda x,n=2: None if (x is None or pd.isna(x)) else round(float(x),n)
tit=pd.read_csv('industry_titles.csv',dtype=str); tit=dict(zip(tit.industry_code,tit.industry_title.str.replace(r'^NAICS \d+ ','',regex=True)))
out={'areas':{}, 'meta':{}}
def yoy(s): return s/s.shift(12)-1
LAMS=[0,0.25,0.5,0.75,1.0]
XH={}
for A in AREAS:
    g=G.loc[A].copy(); g['Rest']=g.Mid+g.Lower
    lev=g[['High','Rest']]
    meas=lev.apply(yoy)
    br=res[A]['bridge'].copy(); br_lev=None
    # bridge for Rest: weight Mid and Lower by lagged employment
    w=g[['Mid','Lower']].shift(12).reindex(br.index).ffill()
    brR=(br.Mid*w.Mid+br.Lower*w.Lower)/(w.Mid+w.Lower)
    B=pd.DataFrame({'High':br.High,'Rest':brR})
    err=(meas.reindex(B.index)-B)                      # measured minus bridge
    # ---- backtest: calibrated nowcast h=1..4 months past the last measured month ----
    origins=pd.date_range('2022-12-01','2026-02-01',freq='MS')
    best=None
    for lam in LAMS:
        e=[]
        for T in origins:
            dl=err.loc[T-pd.DateOffset(months=5):T].mean()
            for h in range(1,5):
                t=T+pd.DateOffset(months=h)
                if t>QLAST: continue
                pred=(B.loc[t,'High']+lam*dl.High)-(B.loc[t,'Rest']+lam*dl.Rest)
                act=meas.loc[t,'High']-meas.loc[t,'Rest']
                e.append((h,pred-act))
        e=pd.DataFrame(e,columns=['h','e']); rm=float((e.e**2).mean()**.5)
        if best is None or rm<best[1]: best=(lam,rm,e)
    lam,rm_now,e=best
    hit=float((np.sign(e.e+0)==np.sign(e.e)).mean())
    dl=err.loc[QLAST-pd.DateOffset(months=5):QLAST].mean()
    now_idx=pd.date_range(QLAST+pd.DateOffset(months=1),CES_LAST,freq='MS')
    ny=pd.DataFrame({c:B.loc[now_idx,c]+lam*dl[c] for c in ['High','Rest']})
    # levels incl. nowcast
    L=lev.copy()
    for t in now_idx:
        L.loc[t]=[L.loc[t-pd.DateOffset(months=12),c]*(1+ny.loc[t,c]) for c in ['High','Rest']]
    L12=L.rolling(12).mean()
    share=(L12.High/(L12.High+L12.Rest))*100
    rel=(L12.High/L12.Rest); rel=rel/rel.loc[BASE]*100
    yy=pd.concat([meas,ny]).sort_index(); gap=(yy.High-yy.Rest)*100
    # ---- projection of relative index: choose linear vs quadratic by backtest, rolling 36-month fit on log(rel) ----
    lr=np.log(rel.dropna())
    def fit_pred(series,T,H,deg,win=36):
        y=series.loc[T-pd.DateOffset(months=win-1):T]; x=np.arange(len(y))
        co=np.polyfit(x,y.values,deg); return np.polyval(co,len(y)-1+np.array(H)), co
    bt={}
    for deg in (1,2):
        errs={12:[],24:[]}
        for T in pd.date_range('2022-12-01',lr.index.max(),freq='MS'):
            if T-pd.DateOffset(months=35)<lr.index.min(): continue
            for h in (12,24):
                t=T+pd.DateOffset(months=h)
                if t in lr.index: errs[h].append(fit_pred(lr,T,[h],deg)[0][0]-lr.loc[t])
        bt[deg]={h:(float(np.sqrt(np.mean(np.square(v)))) if v else None, len(v)) for h,v in errs.items()}
    deg=1 if (bt[1][12][0] or 9)<= (bt[2][12][0] or 9) else 2
    Tend=lr.index.max(); H=np.arange(1,25)
    pr,co=fit_pred(lr,Tend,H,deg)
    # anchor projection at the last value so the line is continuous
    fitted_end=np.polyval(co,35); pr=pr-fitted_end+lr.loc[Tend]
    co2=np.polyfit(np.arange(36),lr.loc[Tend-pd.DateOffset(months=35):Tend].values,2,cov=True)
    curv=float(co2[0][0]); curv_se=float(np.sqrt(co2[1][0,0])); 
    r12=bt[deg][12][0]; r24=bt[deg][24][0] or (r12*2 if r12 else None)
    # nowcast error in log-rel terms: gap rmse (annual pct) /12 per month accumulates into the 12m average only slowly; use a floor
    def band(h): 
        s=r12*h/12 if h<=12 else r12+(r24-r12)*(h-12)/12
        return 1.2816*s
    pdates=[Tend+pd.DateOffset(months=int(h)) for h in H]
    proj=[dict(d=str(t)[:7],v=f(np.exp(v)),lo=f(np.exp(v-band(h))),hi=f(np.exp(v+band(h)))) for t,v,h in zip(pdates,pr,H)]
    # projected yoy gap implied at 12 and 24 months (pct points per year)
    gap12=(pr[11]-lr.loc[Tend])*100; gap24=(pr[23]-pr[11])*100
    # ---- Yale-style dissimilarity of the industry mix vs base ----
    x=d[d.area==A].pivot_table(index='date',columns='industry_code',values='emp',aggfunc='sum').fillna(0).rolling(12).mean()
    DB=pd.Timestamp('2022-12-01'); sh=x.div(x.sum(axis=1),axis=0); dis=(sh.sub(sh.loc[DB],axis=1).abs().sum(axis=1)/2*100).loc[DB:]
    # ---- shift-share: what the local mix alone implies, using national industry growth ----
    us=d[d.area=='US'].pivot_table(index='date',columns='industry_code',values='emp',aggfunc='sum'); usy=us.apply(yoy)
    loc=d[d.area==A].pivot_table(index='date',columns='industry_code',values='emp',aggfunc='sum')
    gmap=d.drop_duplicates('industry_code').set_index('industry_code').g
    imp=[]
    for t in pd.date_range('2023-01-01',QLAST,freq='MS'):
        w0=loc.loc[t-pd.DateOffset(months=12)].dropna(); gy=usy.loc[t].reindex(w0.index)
        ok=gy.notna(); w0=w0[ok]; gy=gy[ok]; hi=gmap.reindex(w0.index)=='High'
        imp.append((t,(np.average(gy[hi],weights=w0[hi])-np.average(gy[~hi],weights=w0[~hi]))*100))
    imp=pd.Series(dict(imp))
    # ---- which high-exposure industries moved (12m avg, base to latest measured) ----
    xh=d[(d.area==A)&(d.g=='High')].pivot_table(index='date',columns='industry_code',values='emp',aggfunc='sum').rolling(12).mean()
    tb=pd.DataFrame({'base':xh.loc[BASE],'now':xh.loc[QLAST]}).dropna(); tb=tb[tb.base>0]
    tb['chg']=(tb.now/tb.base-1)*100; tb['sh']=tb.base/ (x.loc[BASE].sum())*100
    tb=tb.sort_values('base',ascending=False).head(12)
    XH[A]=xh[list(tb.index)]
    rest_chg=(L12.Rest.loc[QLAST]/L12.Rest.loc[BASE]-1)*100; hi_chg=(L12.High.loc[QLAST]/L12.High.loc[BASE]-1)*100
    ser=lambda s,n=2,start='2019-12-01': [dict(d=str(t)[:7],v=f(v,n)) for t,v in s.loc[start:].items() if pd.notna(v)]
    lR=np.log(L12.Rest.dropna()); cR=np.polyfit(np.arange(36),lR.iloc[-36:].values,1); projR=np.exp(lR.iloc[-1]+cR[0]*H)
    iH=L12.High/L12.High.loc[BASE]*100; iR=L12.Rest/L12.Rest.loc[BASE]*100
    out['areas'][A]=dict(name=NAME[A],group=GROUP[A],coverage=f(COV.get(A,1)*100,0),idxH=ser(iH,2,'2022-11-01'),idxR=ser(iR,2,'2022-11-01'),projR=[f(v/L12.Rest.loc[BASE]*100) for v in projR],
        share=ser(share), rel=ser(rel), yoyH=ser(yy.High*100,2,'2020-01-01'), yoyR=ser(yy.Rest*100,2,'2020-01-01'), gap=ser(gap,2,'2020-01-01'),
        proj=proj, proj_model='straight trend' if deg==1 else 'curved trend', bt={str(k):{str(h):[f(v[0]*100,2) if v[0] else None,v[1]] for h,v in bb.items()} for k,bb in bt.items()},
        curv=f(curv*1e4,3), curv_se=f(curv_se*1e4,3), gap12=f(gap12), gap24=f(gap24),
        lam=lam, now_rmse=f(rm_now*100,2), now_n=int(len(e)), delta=dict(High=f(dl.High*100),Rest=f(dl.Rest*100)),
        dis=ser(dis,2,'2022-12-01'), implied=ser(imp,2,'2023-01-01'),
        hi_chg=f(hi_chg), rest_chg=f(rest_chg),
        inds=[dict(c=c,n=('Other '+tit.get(c[:3],c[:3]).lower() if c.endswith('R') and not c.endswith('RR') else ('Other '+{'31':'manufacturing','44':'retail trade','48':'transportation and warehousing'}.get(c[:2],tit.get(c[:2],c[:2]).lower()) if c.endswith('RR') else tit.get(c,c))),sh=f(r.sh,1),chg=f(r.chg,1)) for c,r in tb.iterrows()],
        last_meas=str(QLAST)[:7], last_now=str(CES_LAST)[:7])
    print(A,'lam',lam,'now rmse pp',round(rm_now*100,2),'| proj model deg',deg,'bt',{k:{h:(round(v[0]*100,2) if v[0] else None,v[1]) for h,v in b.items()} for k,b in bt.items()},'| curv',round(curv*1e4,3),'se',round(curv_se*1e4,3))
    print('   share base/now/nowcast',round(share.loc[BASE],2),round(share.loc[QLAST],2),round(share.iloc[-1],2),'rel now',round(rel.loc[QLAST],2),round(rel.iloc[-1],2),'proj12',proj[11],'proj24',proj[23])
    print('   gap last meas 6m avg',round(gap.loc[:QLAST].iloc[-6:].mean(),2),'nowcast',gap.loc[now_idx].round(2).tolist(),'implied by mix 6m avg',round(imp.iloc[-6:].mean(),2),'| hi_chg',round(hi_chg,1),'rest_chg',round(rest_chg,1),'dis',round(dis.iloc[-1],2))
# US industry change for the same codes (comparison column)
ush=d[(d.area=='US')].pivot_table(index='date',columns='industry_code',values='emp',aggfunc='sum').rolling(12).mean()
uschg=((ush.loc[QLAST]/ush.loc[BASE]-1)*100)
TS=[t for t in ush.index if t>=BASE and t<=QLAST and (t.month%3==2 or t==QLAST)]
out['meta']['ts_dates']=[str(t)[:7] for t in TS]
for A in AREAS:
    for r in out['areas'][A]['inds']:
        r['us']=f(uschg.get(r['c']),1); r['x']=f(sc[r['c']][0],2)
        r['ts']=[f(v,1) for v in (XH[A][r['c']].reindex(TS)/XH[A][r['c']].loc[BASE]*100)]
        r['ts_us']=[f(v,1) for v in (ush[r['c']].reindex(TS)/ush[r['c']].loc[BASE]*100)] if r['c'] in ush.columns else None
ex=out['areas']['US']['share'][-5]['v']
for A in AREAS:
    s=[p['v'] for p in out['areas'][A]['share'] if p['d']==str(QLAST)[:7]][0]; out['areas'][A]['exp_index']=f(s/ [p['v'] for p in out['areas']['US']['share'] if p['d']==str(QLAST)[:7]][0]*100,0); out['areas'][A]['share_now']=s
out['meta'].update(dict(cuts=S['cut'],base='2022-11',qlast=str(QLAST)[:7],ceslast=str(CES_LAST)[:7]))
pickle.dump(out,open('stage2.pkl','wb'))
print({A:(out['areas'][A]['exp_index'],out['areas'][A]['share_now']) for A in AREAS})


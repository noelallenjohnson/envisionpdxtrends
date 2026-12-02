"""Saves this run's estimates and projections so later runs can score them against measured data."""
import json, os, datetime
D=json.load(open('data/jobs_data.json')); os.makedirs('history',exist_ok=True)
keep={'generated':D['meta']['generated'],'measured_through':D['meta']['qlast'],'estimate_through':D['meta']['ceslast'],'areas':{}}
for k,a in D['areas'].items():
    ql=D['meta']['qlast']
    keep['areas'][k]={'estimate_gap':[p for p in a['gap'] if p['d']>ql],'estimate_rel':[p for p in a['rel'] if p['d']>ql],'estimate_share':[p for p in a['share'] if p['d']>ql],
                      'projection':a['proj'],'projection_model':a['proj_model'],'projection_curve':a['proj_curve'],'tuning_weight':a['lam'],'backtest_gap_miss_pp':a['now_rmse'],'backtest':a['bt'],'shape':a['shape']}
fn=f"history/{D['meta']['generated'][:7]}.json"; json.dump(keep,open(fn,'w'),indent=1); json.dump(D,open(f"history/{D['meta']['generated'][:7]}_page_data.json",'w'),separators=(',',':')); print('saved',fn)

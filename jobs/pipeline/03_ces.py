"""Monthly payroll survey (CES) for the US, Oregon and the Portland metro from the BLS API.\nWithout a registration key the API allows very few requests per day from a shared address, so this retries with pauses.\nSet BLS_API_KEY to use a free registered key. Note: the keyless API returns at most ten years."""
import os; os.chdir("data")
import json, urllib.request, pandas as pd, time, os, pickle
sec=['05000000','10000000','20000000','31000000','32000000','41420000','42000000','43000000','44220000','50000000','55520000','55530000','60540000','60550000','60560000','65610000','65620000','70710000','70720000','80000000']
det=['50511000','50513000','50516000','50517000','50518000','50519000','60541100','60541200','60541300','60541500','60541600','60541700','60541800','60541900','60561300','60561400','60561100','60561600','60561700','55522000','55523000','55524000','65621000','65622000','65623000']
loc=['05000000','15000000','20000000','30000000','31000000','32000000','41000000','42000000','43000000','50000000','55000000','55520000','55530000','60000000','60540000','60550000','60560000','65000000','65610000','65620000','70000000','70710000','70720000','80000000','90000000']
qs={'us_sec':['CEU'+s+'01' for s in sec],'us_det':['CEU'+s+'01' for s in det],'or':['SMU4100000'+s+'01' for s in loc],'msa':['SMU4138900'+s+'01' for s in loc]}
import datetime; Y=str(datetime.date.today().year)
KEY=os.environ.get('BLS_API_KEY')
done={}
for attempt in range(40):
    todo=[k for k in qs if k not in done]
    if not todo: break
    for k in todo:
        body=json.dumps(dict({'seriesid':qs[k],'startyear':str(int(Y)-7),'endyear':Y},**({'registrationkey':KEY} if KEY else {}))).encode()
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request('https://api.bls.gov/publicAPI/'+('v2' if KEY else 'v1')+'/timeseries/data/',data=body,headers={'Content-type':'application/json'}),timeout=90))
        except Exception as e: print(k,'err',str(e)[:50],flush=True); continue
        if 'series' not in j.get('Results',{}): print(attempt,k,'refused',flush=True); time.sleep(3); continue
        rows=[(k,s['seriesID'],int(o['year']),int(o['period'][1:]),float(o['value'].replace(',','')) if o['value'] not in('-','') else None,'') for s in j['Results']['series'] for o in s['data'] if o['period'].startswith('M') and o['period']!='M13']
        done[k]=rows; pickle.dump(done,open('ces_parts.pkl','wb')); print(attempt,k,'OK',len(rows),flush=True)
    time.sleep(25)
print('have',list(done),flush=True)

assert len(done)==4, 'BLS API did not return all four groups; rerun later or set BLS_API_KEY'

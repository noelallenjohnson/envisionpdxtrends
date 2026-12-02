"""Downloads public inputs into ./data. Safe to re-run; existing files are kept."""
import os, urllib.request, concurrent.futures as cf, datetime
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.makedirs('data/qcew',exist_ok=True); os.makedirs('data/qwi',exist_ok=True); os.chdir('data')
from areas import ALL,MAP_ONLY
AREAS=[a[1] for a in ALL+MAP_ONLY]
THIS=datetime.date.today().year
jobs=[(y,q,a) for y in range(2019,THIS+1) for q in (1,2,3,4) for a in AREAS]
def get(j):
    y,q,a=j; fn=f'qcew/{a}_{y}q{q}.csv'
    if os.path.exists(fn) and os.path.getsize(fn)>1000 and y<THIS-1: return
    try:
        b=urllib.request.urlopen(f'https://data.bls.gov/cew/data/api/{y}/{q}/area/{a}.csv',timeout=90).read()
        if len(b)>1000: open(fn,'wb').write(b)
        elif not os.path.exists(fn): print('QCEW empty reply',fn)
    except Exception as e:
        if '404' not in str(e): print('QCEW problem',fn,str(e)[:60])
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(get,jobs))
def dl(url,fn,force=False):
    if os.path.exists(fn) and os.path.getsize(fn)>1000 and not force: return True
    try:
        b=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (envisionpdxtrends jobs refresh)'}),timeout=180).read()
        if fn.endswith('.xlsx') and b[:2]!=b'PK': raise ValueError('reply was not a spreadsheet')
        if len(b)<1000: raise ValueError('empty reply')
        open(fn,'wb').write(b); return True
    except Exception as e: print('could not get',fn,str(e)[:60]); return os.path.exists(fn) and os.path.getsize(fn)>1000 and fn.endswith('.xlsx')
dl('https://raw.githubusercontent.com/openai/GPTs-are-GPTs/main/data/occ_level.csv','occ_level.csv')
dl('https://data.bls.gov/cew/doc/titles/industry/industry_titles.csv','industry_titles.csv')
for n in ('National','State','Sector'): dl(f'https://www.census.gov/hfp/btos/downloads/{n}.xlsx',{'National':'btos_nat.xlsx','State':'btos_state.xlsx','Sector':'btos_sector.xlsx'}[n],force=True)
# latest three months of CPS basic monthly files (for the industry exposure roll-up)
MON=['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec']; got=[]; d=datetime.date.today().replace(day=1)
for _ in range(14):
    d=(d-datetime.timedelta(days=1)).replace(day=1); m=MON[d.month-1]; yy=str(d.year)[2:]; fn=f'cps_{d.year}_{d.month:02d}.csv'
    base=f'https://www2.census.gov/programs-surveys/cps/datasets/{d.year}/basic/'
    if dl(base+f'{m}{yy}pub.csv',fn):
        got.append(fn)
        dl(base+'cps_industry_codes.csv','cps_industry_codes.csv'); dl(base+'cps_occupation_codes.csv','cps_occupation_codes.csv')
    if len(got)==3: break
open('cps_files.txt','w').write('\n'.join(got)); print('CPS months used:',got)
# jobs by age (Census Quarterly Workforce Indicators, bulk files, three-digit industries, private ownership)
for st,geo in (('or','gc'),('wa','gc'),('or','gs')):
    dl(f'https://lehd.ces.census.gov/data/qwi/latest_release/{st}/qwi_{st}_sa_f_{geo}_n3_op_u.csv.gz',f'qwi/{st}_{geo}_n3.csv.gz',force=True)

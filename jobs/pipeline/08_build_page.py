"""Builds jobs.html (Job Trends) for envisionpdxtrends.com from jobs_data.json.
All of the page's wording lives here. Styling is taken from the housing page so the two match.
Usage: python3 08_build_page.py data/jobs_data.json site_css.txt jobs.html ../index.html"""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
data_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'data', 'jobs_data.json')
css_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'site_css.txt')
out_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', 'jobs.html')
housing_url = sys.argv[4] if len(sys.argv) > 4 else '../index.html'
audit_url = sys.argv[5] if len(sys.argv) > 5 else 'audit.html'
D = json.load(open(data_path))
# keep only what the page draws
KEEP = ('name', 'group', 'coverage', 'idxH', 'idxR', 'projR', 'rel', 'proj', 'proj_model', 'shape', 'bt', 'now_rmse', 'now_n',
        'dis', 'implied', 'gap', 'hi_chg', 'rest_chg', 'inds', 'share_now', 'exp_index')
D['areas'] = {k: {f: a[f] for f in KEEP if f in a} for k, a in D['areas'].items()}
CSS = open(css_path).read()

EXTRA_CSS = """
.forces{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;width:100%;padding-bottom:8px;border-bottom:1px solid var(--rule);margin-bottom:4px}
.forces .lbl{font:700 20px/1.1 var(--display);color:var(--purple)}
.forces .seg a{font:600 14px var(--body);padding:7px 14px;text-decoration:none;color:var(--purple);background:#fff;display:block}
.forces .seg a[aria-current=page]{background:var(--purple);color:#fff}
.picker{background:var(--wash);border-left:6px solid var(--purple);padding:14px 18px;margin:18px 0 10px;display:grid;gap:10px}
.picker .row{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center}
.picker .row>b{font:600 13px var(--body);letter-spacing:.06em;text-transform:uppercase;color:var(--ink2);min-width:150px}
.picker .seg{flex-wrap:wrap}
.picker label{font-size:14px;display:inline-flex;gap:6px;align-items:center;cursor:pointer}
.legend i.dash{background:none;border-top:3px dashed var(--ink);height:0;width:18px;vertical-align:3px}
.legend i.line{height:3px;width:18px;vertical-align:3px;border-radius:0}
.legend i.bandsw{background:var(--band);border:1px solid var(--purple)}
.legend i.gapsw{background:#E9DDF3}
.barrow text{font:12px var(--body);fill:var(--ink)}
table.wide th:nth-child(3){text-align:left}
.cap{font-size:15px;color:var(--ink2);max-width:80ch;margin:6px 0 0}
details.more{border-top:1px solid var(--rule);margin-top:34px;padding-top:18px}
details.more>summary{font:700 22px/1.2 var(--display);cursor:pointer;color:var(--ink);padding:6px 0}
details.more>summary:hover{color:var(--purple)}
#mapbox{border:1px solid var(--rule);background:#fff;overflow-x:auto}
@media(max-width:700px){#mapbox svg{min-width:700px}}
.mapctl{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;margin:10px 0 4px}
.mapctl input[type=range]{flex:1;min-width:220px;accent-color:var(--purple)}
.mapctl b{font:700 20px var(--display);min-width:150px}
.rates td.dir{font-weight:600}.rates td.dn{color:var(--purple)}.rates td.up{color:#00707A}
.rates td:first-child i{display:inline-block;width:14px;height:4px;margin-right:7px;vertical-align:3px}
.mini{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px 18px;margin-top:10px}
.mini .ex{font-size:11.5px;line-height:1.4;color:var(--ink2);margin:2px 0 6px}
.mini>div{border-top:2px solid var(--ink)}.mini h4{font:600 13px/1.25 var(--body);margin:6px 0 2px;min-height:2.5em}
.scen{background:var(--wash);border-left:6px solid var(--gold);padding:16px 18px;margin:18px 0}
.scen .mapctl b{min-width:70px}
.picker .seg button{font-size:14px}

.auditlink{display:inline-block;font:600 16px var(--body);color:#fff;background:var(--purple);padding:10px 18px;text-decoration:none;margin-top:4px}.auditlink:hover{background:var(--purple-deep)}
h1.find{max-width:44ch;font-size:clamp(26px,3.4vw,38px)}
"""

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Envision Portland Trends: Job Trends</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Zilla+Slab:wght@400;600;700&family=Libre+Franklin:wght@400;500;600&display=swap" rel="stylesheet">
<style>__CSS__</style></head>
<body>
<header class="top"><div class="bar">
<div class="forces"><span class="lbl">Structural Forces:</span><span class="seg" role="group" aria-label="Visualization theme"><a href="__HOUSING__">Housing Trends</a><a href="#top" aria-current="page">Job Trends</a></span></div>
<nav aria-label="Sections"><a href="#shift">Comparative Impacts</a><a href="#kinds">Kinds of Work</a><a href="#adoption">Adoption</a><a href="#more">More Detail</a><a href="#method">Method</a><a href="__AUDIT__">Audit</a><a href="#about">About</a></nav>
</div></header>
<main id="top">
<div class="hero"><div class="eyebrow">Job trends in Portland-area and Oregon counties &middot; 2022 to 2028</div>
<p class="welcome">This is an attempt to reflect local job trends in the age of today's AI-driven economy through the lens of the published methods being developed by Stanford, Yale, and Goldman Sachs. It is a mirror, updated each month, so that the electorate and the elected can ponder what they see and decide if they like it or want to opt for change.</p>
<p class="welcome" style="margin-top:10px">It does not claim these models are right. They are respected and influential, and each offers a view of which kinds of work AI reaches first. This page shows what our local job records look like if they are correct.</p>
<p><a class="auditlink" href="__AUDIT__">Audit the methods, data and assumptions &rarr;</a></p>
</div>

<section id="shift" style="border-top:0;margin-top:0;padding-top:0">
<h1 class="find"><span class="theme">Visualization Theme 1: Comparative Impacts</span><span id="find"></span></h1>
<p class="lede" id="lede1"></p>
<p class="cap" style="margin-bottom:10px">"AI-exposed" is the models' label for the fifth of industries whose work they rate as most open to AI, such as software, consulting, banking, insurance, legal and accounting services. It is a classification, not a finding that AI changed these jobs. <a href="__AUDIT__">How it is assigned</a>.</p>
<div class="picker">
 <div id="geo"></div>
 <div class="row"><b>Workers</b><span class="seg" id="age" role="group" aria-label="Workers"><button data-v="all" aria-pressed="true">All ages</button><button data-v="young" aria-pressed="false">Ages 22 to 24</button></span>
 <b style="min-width:0;margin-left:14px">View</b><span class="seg" id="view" role="group" aria-label="View"><button data-v="flat" aria-pressed="true">Chart</button><button data-v="map" aria-pressed="false">Map of Oregon</button></span>
 <span class="note" style="margin:0">Select one place, or several to compare.</span></div>
</div>
<figure id="flatfig"><figcaption id="cap1"></figcaption>
<div class="legend" id="lg1"></div>
<div class="chart" id="c1"></div>
<p class="cap" id="sub1"></p>
<div class="tw"><table class="rates" id="rates"></table></div>
<p class="cap">"Per year" is the compound annual rate since November 2022. "Direction" compares the latest twelve months with the twelve months before: it shows whether the rate of change is itself speeding up or slowing down. Measured figures only.</p>
<div class="ctrl"><button class="tbtn" data-t="t1">Show table</button></div><div class="tw" id="t1" hidden></div></figure>
<figure id="mapfig" hidden><figcaption>Jobs in AI-exposed industries relative to all other jobs, by county, since November 2022</figcaption>
<div class="mapctl"><button class="tbtn" id="play">Play</button><input type="range" id="mapt" min="0" max="1" step="0.01" value="1" aria-label="Month"><b id="mapd"></b></div>
<div class="mapctl"><span>Height:</span><span class="note" style="margin:0">subtle</span><input type="range" id="mapr" min="20" max="110" step="1" value="55" aria-label="Height of towers and depth of holes" style="max-width:420px"><span class="note" style="margin:0">exaggerated</span></div>
<div id="mapbox"></div>
<p class="cap">This is an illustration, not a map to scale: counties keep their shapes and rough positions, but small ones are drawn larger and large ones smaller, and the ten selected counties are drawn largest. The view is straight down, with north up, and every county starts flat at ground level in November 2022. A county becomes a teal tower rising toward you as its AI-exposed jobs pull ahead of its other jobs, and a purple hole sinking away as they fall behind. As from a plane over the middle of the state, towers lean outward and you see the far wall inside each hole. Grey counties have too few AI-exposed jobs in public records to show. All workers; measured through <span class="ql"></span>, with a current estimate for the ten selected counties through <span class="cl"></span>. Hover a county for its figure. On a phone, swipe the map sideways.</p></figure>
</section>

<section id="kinds"><h1><span class="theme">Visualization Theme 2: Kinds of Work</span>Which of the industries the models rate as AI-exposed are changing most</h1>
<div class="picker" style="margin-top:0"><div class="row"><b>Show</b><span class="seg" id="kview" role="group" aria-label="Kinds of work view"><button data-v="bars" aria-pressed="true">Change to date</button><button data-v="time" aria-pressed="false">Over time</button></span></div></div>
<figure id="barsfig"><figcaption>Change in jobs since November 2022, <span class="an"></span> compared with the same industry nationally</figcaption>
<div class="legend"><span><i style="background:var(--s75)"></i><span class="an"></span></span><span><i style="background:#999"></i>United States</span></div>
<div class="chart" id="c4"></div></figure>
<figure id="timefig" hidden><figcaption>Jobs in each industry since November 2022 (= 100), <span class="an"></span></figcaption>
<div class="legend" id="lgk"></div>
<div class="mini" id="mini"></div></figure>
<p class="cap">The twelve largest AI-exposed industries in <span class="an"></span>, ordered by size. Measured, twelve-month average through <span class="ql"></span>. "Other" rows hold jobs whose finer detail is withheld to protect individual employers.</p>
<div class="ctrl"><button class="tbtn" data-t="t4">Show table</button></div><div class="tw" id="t4" hidden></div>
</section>

<section id="adoption"><h1><span class="theme">Visualization Theme 3: Adoption</span>If more businesses adopt AI, what does the pattern so far imply here?</h1>
<p class="lede">Circles: sectors, by size. Across, X-axis ranking by AI adoption. Vertical: Y-axis ranking by job growth/decline.</p>
<div class="scen"><h3 style="margin-top:0">What if adoption keeps rising? Move the slider and watch the circles.</h3>
<div class="mapctl"><span>Share of U.S. businesses using AI:</span><b id="scv"></b><input type="range" id="scs" min="25" max="50" step="1" value="25" aria-label="Assumed share of businesses using AI"></div>
<p id="sctxt" style="margin:8px 0 0"></p></div>
<figure><figcaption>AI adoption by sector and that sector's job growth, <span class="an"></span></figcaption>
<div class="legend"><span><i style="background:var(--s75);opacity:.5;border-radius:50%"></i>Sector under the assumption</span><span><i style="background:none;border:1.5px dashed var(--ink2);border-radius:50%"></i>Where it is today</span><span><i class="line" style="background:#111;width:2px;height:14px;vertical-align:-3px"></i>Range the evidence allows</span></div>
<div class="chart" id="c7"></div>
<p class="cap" id="sectxt"></p>
<p class="cap">The movement is an illustration, not a forecast. Each sector follows its own national record: over the months the survey has asked, how that sector's job growth moved, relative to all jobs, as its own adoption rose. That record is about a year long, it is a correlation, and other forces moved these sectors over the same months, so it does not show that adoption causes the change. Sectors with a thin record are pulled toward the average. Where a vertical line crosses a circle's starting height, the direction itself is uncertain. The slider stops at double today's adoption because the record cannot support going further.</p>
<div class="ctrl"><button class="tbtn" data-t="t7">Show table</button></div><div class="tw" id="t7" hidden></div></figure>
</section>

<details class="more" id="more"><summary>More detail</summary>
<h3>How much is the county's mix, and how much is the county?</h3>
<p id="mixcall"></p>
<h3>How fast is business adoption rising?</h3>
<figure><figcaption>Share of businesses that used AI in the prior two weeks</figcaption>
<div class="legend"><span><i class="line" style="background:var(--s14)"></i>Oregon</span><span><i class="line" style="background:var(--ink)"></i>United States</span><span><i style="background:#F4E7C8"></i>Oregon's margin of error</span></div>
<div class="chart" id="c6"></div>
<p class="cap">Census Bureau survey tracked by Goldman Sachs. It is published for states, not counties.</p>
<div class="ctrl"><button class="tbtn" data-t="t6">Show table</button></div><div class="tw" id="t6" hidden></div></figure>
<h3>Is the make-up of work changing faster here?</h3>
<p>The Yale Budget Lab measures how different today's mix of work is from the mix when ChatGPT arrived. Here the same index is computed for the mix of industries: the share of jobs that would have to change industry to restore the 2022 mix. Smaller places always show more movement, because one employer's decision moves the needle.</p>
<figure><figcaption>Share of jobs that would have to change industry to restore the 2022 mix</figcaption>
<div class="legend" id="lg5"></div><div class="chart" id="c5"></div>
<div class="ctrl"><button class="tbtn" data-t="t5">Show table</button></div><div class="tw" id="t5" hidden></div></figure>
<h3>How the projection is chosen</h3>
<p id="headnote"></p>
</details>

<details class="more" id="method"><summary>What this mirror shows, and what it cannot</summary>
<p><strong>It shows jobs, not residents, by county.</strong> Every figure counts private-sector jobs located in a county, from the quarterly payroll records employers file with the state (Bureau of Labor Statistics, Quarterly Census of Employment and Wages). These records are published by county, not by city, so Portland is seen through Multnomah County. Government jobs are not yet included.</p>
<p><strong>It does not test the models, and it cannot show cause.</strong> The page takes the three groups' published approaches as given and asks what local records look like through them. AI-exposed jobs falling behind is what the three research teams look for, but the same pattern can come from interest rates, from employers unwinding pandemic-era hiring, from head offices moving, or from local conditions. In most places shown here the gap was already open in 2023, within months of ChatGPT's release, so AI cannot be assumed to be the whole explanation. The page reports the pattern and leaves the cause open.</p>
<p><strong>Records can move for clerical reasons.</strong> Each employer is assigned one industry and one county in these records. When an employer is recoded, or changes how it reports its sites, thousands of jobs can appear to move in a single month. A step in Multnomah County in January 2024 looks like this and has not been explained. The projection has not yet been scored against new records; that begins when the next quarter is published, around March 2027.</p>
<p><strong>AI can add jobs as well as remove them.</strong> Data centers are counted in the information sector, which scores as AI-exposed. In a county where data centers are being built and staffed, AI-exposed jobs can rise. Where only one or two employers operate in an industry, as with data centers in Crook County, their job counts are withheld from public records and do not appear here at all.</p>
<p><strong>Rates and their direction.</strong> A level says where things stand. A rate says how fast they are moving. The direction column says whether that rate is itself rising or falling, which is the earliest sign of a trend compounding or fading. It compares the latest twelve months with the twelve before, so a single unusual year can move it.</p>
<p><strong>Solid, dashed, shaded.</strong> Solid lines are measured and end in <span class="ql"></span>, because county records arrive about five months late. Dashed lines are a current estimate through <span class="cl"></span>: the monthly payroll survey for each sector, for the Portland metro or for Oregon, is applied to the county's mix of industries and adjusted by how far that calculation has missed in the past. The shaded range is a projection of the last three years' trend, 24 months ahead.</p>
<p><strong>The width of the shaded range is earned.</strong> Each month the method is re-tested against every past month for which the answer is now known, and the range is set by the size of those misses. A small county, or a method that tests poorly, gets a wide range. <span id="tunetxt"></span></p>
<p><strong>Ages 22 to 24.</strong> The Stanford study finds the clearest effects among the youngest workers. That view uses the Census Bureau's Quarterly Workforce Indicators, which report jobs by age and industry for each county. It is measured only, runs through <span class="aq"></span>, and uses broader industry groups. In small counties it rests on a few dozen or a few hundred jobs.</p>
<p><strong>How exposure is scored.</strong> Occupation scores come from Eloundou, Manning, Mishkin and Rock, "GPTs are GPTs" (<a href="https://www.science.org/doi/10.1126/science.adj0998" target="_blank" rel="noopener">Science, 2024</a>), the measure used in the Stanford study and one of those used by Yale. Each industry's score is the average for the people who work in it, from the Census Bureau's Current Population Survey. Industries are ranked, and the most-exposed fifth by national jobs, such as software and computer services, accounting, insurance, banking, legal services and corporate head offices, is the group called AI-exposed on this page.</p>
<h3>The three published methods</h3>
<div class="tw"><table class="wide"><thead><tr><th>Source</th><th>What it does nationally</th><th>How it is applied here</th></tr></thead><tbody>
<tr><td><a href="https://digitaleconomy.stanford.edu/publication/canaries-in-the-coal-mine/" target="_blank" rel="noopener">Stanford Digital Economy Lab</a>, "Canaries in the Coal Mine?"</td><td class="l">Compares employment in the most and least AI-exposed occupations, by age, using private payroll records.</td><td class="l">The same comparison for industries in each county, for all ages and for ages 22 to 24. Themes 1 and 2.</td></tr>
<tr><td><a href="https://budgetlab.yale.edu/topic/artificial-intelligence" target="_blank" rel="noopener">Yale Budget Lab</a>, "Tracking the Impact of AI on the Labor Market"</td><td class="l">Measures how fast the national mix of occupations is changing.</td><td class="l">The same index for each county's mix of industries. More Detail.</td></tr>
<tr><td><a href="https://www.gspublishing.com/content/research/en/reports/2026/09/01/d55f74c5-6e25-4bc3-98e4-dac4da447611.html" target="_blank" rel="noopener">Goldman Sachs</a>, "AI Adoption Tracker"</td><td class="l">Tracks the share of businesses using AI and relates adoption by sector to labor market outcomes.</td><td class="l">The same Census survey and the same sector comparison, applied to each county's mix. Theme 3.</td></tr>
</tbody></table></div>
<p class="note">None of these organizations has studied these counties, reviewed this page, or endorsed it. The figures here are this project's application of their published methods to public records.</p>
<p class="note">Sources: Bureau of Labor Statistics, Quarterly Census of Employment and Wages, private ownership, through <span class="ql"></span>, and Current Employment Statistics through <span class="cl"></span> (latest months preliminary). Census Bureau, Quarterly Workforce Indicators through <span class="aq"></span>; Business Trends and Outlook Survey through <span class="bl"></span>; Current Population Survey. County outlines from the U.S. Census Bureau via us-atlas. Page data compiled <span class="gen"></span>.</p>
<p><a class="auditlink" href="__AUDIT__">Audit the methods, data and assumptions &rarr;</a></p>
</details>

<section id="about"><h2>About this jobs data visualization</h2>
<p>Envision Portland Trends began in the summer of 2020 as a project to visualize the city's own housing data. The name centers one idea: whatever the subject, housing or employment, it is only being visualized and continually updated, so that the electorate or the elected can ponder what they see in the mirror. It is not a study. Where the page estimates or projects, it says so and shows how wide the uncertainty is.</p></section>

<footer><p>&copy; 2026 Conrad / Old i, LLC. Licensed under <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/" target="_blank" rel="license noopener">CC BY-NC-ND 4.0</a>. Measured data through <span class="ql"></span>; current estimate through <span class="cl"></span>.</p>
<p>The underlying employment and survey records are public records of the U.S. Bureau of Labor Statistics and the U.S. Census Bureau. The public sources are believed to be reliable, but are provided without warranty. Note, that corrections are welcomed. The compiled and classified data series, the current estimates and projections, along with the visualizations are the proprietary work of Conrad / Old i, LLC.</p>
<p>Figures and charts may be quoted or reproduced, unchanged and for non-commercial purposes, with acknowledgement: &ldquo;Source: envisionpdxtrends.com / Old i, LLC&rdquo; and we hope this work is helpful. Commercial use, adaptations, or republishing the data series in bulk requires written permission.</p>
<p><strong>Cite as:</strong> Johnson, N. A., et al. (2026). <em>Envision Portland Trends: Local job trends in the age of today's AI-driven economy</em>. Conrad / Old i, LLC. https://envisionpdxtrends.com</p></footer>
</main>
<script>
const D=__DATA__;
const SHORT={}, IN={};
Object.keys(D.areas).forEach(k=>{const n=D.areas[k].name;SHORT[k]=n;IN[k]=k==='US'?'the United States':n});
const LBL=k=>D.areas[k].name.replace(' County','');
const PAL=['#500082','#00909A','#A86F00','#C2185B','#2E6FBF','#5E8C31','#111111','#8E5BD0','#D2691E','#008060','#7A7A7A','#B5179E'];
let SEL=['MULT'], AGE='all', VIEW='flat', KV='bars', SC=25;
const A0=()=>SEL[0], colOf=k=>PAL[SEL.indexOf(k)%PAL.length];
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], MONL=['January','February','March','April','May','June','July','August','September','October','November','December'];
const mi=d=>(+d.slice(0,4))*12+(+d.slice(5,7))-1, ml=d=>MON[+d.slice(5,7)-1]+' '+d.slice(0,4), mll=d=>MONL[+d.slice(5,7)-1]+' '+d.slice(0,4);
const qi=q=>(+q.slice(0,4))*12+(+q.slice(6))*3-1, ql=q=>'Q'+q.slice(6)+' '+q.slice(0,4), qll=q=>['first','second','third','fourth'][+q.slice(6)-1]+' quarter of '+q.slice(0,4);
const fx=(v,n=1)=>v==null||isNaN(v)?'':(+v).toFixed(n), sg=(v,n=1)=>v==null||isNaN(v)?'':(+Math.abs(v).toFixed(n)===0?'':(v>0?'+':'\u2212'))+Math.abs(v).toFixed(n);
const QL=D.meta.qlast, CL=D.meta.ceslast, QI=mi(QL), B0=mi('2022-11');
const at=(arr,d)=>{const p=arr.find(p=>p.d===d);return p?p.v:null};
const avg=a=>a.reduce((s,v)=>s+v,0)/a.length;
function svg(w,h){return {w,h,s:[`<svg viewBox="0 0 ${w} ${h}" role="img">`],add(x){this.s.push(x)},end(){return this.s.join('')+'</svg>'}}}
function nice(lo,hi,n=5){const r=hi-lo||1,st0=Math.pow(10,Math.floor(Math.log10(r/n)));let st=st0;for(const m of [1,2,2.5,5,10]){if(r/(st0*m)<=n){st=st0*m;break}}const a=Math.floor(lo/st)*st,b=Math.ceil(hi/st)*st,t=[];for(let v=a;v<=b+1e-9;v+=st)t.push(+v.toFixed(6));return t}
function lineChart(id,o){
  const W=o.W||1040,H=o.h||380,L=o.L==null?56:o.L,R=o.right==null?110:o.right,T=o.T==null?16:o.T,B=o.B==null?34:o.B,el=typeof id==='string'?document.getElementById(id):id;
  let xs=[],ys=[];o.series.forEach(s=>s.pts.forEach(p=>{xs.push(p.x);ys.push(p.v)}));
  if(o.band)o.band.pts.forEach(p=>{xs.push(p.x);ys.push(p.lo,p.hi)});
  const x0=Math.min(...xs),x1=Math.max(...xs);let lo=Math.min(...ys),hi=Math.max(...ys);if(o.zero){lo=Math.min(lo,0);hi=Math.max(hi,0)}if(o.ref!=null){lo=Math.min(lo,o.ref);hi=Math.max(hi,o.ref)}
  if(o.yr){lo=o.yr[0];hi=o.yr[1]}
  const pad=(hi-lo)*0.08;const tk=o.yr?nice(lo,hi,o.nt||4):nice(o.floor0?0:lo-pad,hi+pad,o.nt||6);lo=tk[0];hi=tk[tk.length-1];
  const X=x=>L+(x-x0)/(x1-x0)*(W-L-R),Y=v=>T+(hi-Math.max(lo,Math.min(hi,v)))/(hi-lo)*(H-T-B);
  const g=svg(W,H);
  tk.forEach(v=>g.add(`<line class="grid" x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}"/><text class="ax" x="${L-8}" y="${Y(v)+4}" text-anchor="end">${o.yf?o.yf(v):v}</text>`));
  if(o.zero)g.add(`<line x1="${L}" x2="${W-R}" y1="${Y(0)}" y2="${Y(0)}" stroke="#111" stroke-width="1"/>`);
  if(o.ref!=null)g.add(`<line x1="${L}" x2="${W-R}" y1="${Y(o.ref)}" y2="${Y(o.ref)}" stroke="#111" stroke-width="1"/>`);
  if(x1-x0<=30){for(let m=Math.ceil(x0);m<=x1;m++)if(m%2===0)g.add(`<line class="grid" x1="${X(m)}" x2="${X(m)}" y1="${T}" y2="${H-B}"/><text class="ax" x="${X(m)}" y="${H-B+16}" text-anchor="middle">${MON[m%12]} ${Math.floor(m/12)}</text>`)}
  else for(let m=Math.ceil(x0/12)*12;m<=x1;m+=12)g.add(`<line class="grid" x1="${X(m)}" x2="${X(m)}" y1="${T}" y2="${H-B}"/><text class="ax" x="${X(m)}" y="${H-B+16}" text-anchor="middle">${o.yy?"'"+String(m/12).slice(2):m/12}</text>`);
  if(o.vline!=null)g.add(`<line x1="${X(o.vline)}" x2="${X(o.vline)}" y1="${T}" y2="${H-B}" stroke="var(--ink2)" stroke-dasharray="2 3"/><text class="bandl" x="${X(o.vline)+5}" y="${T+11}">${o.vlabel||''}</text>`);
  if(o.gap){const a=o.gap.a,b=o.gap.b;g.add(`<path d="M${a.map(q=>X(q.x)+','+Y(q.v)).join('L')}L${b.slice().reverse().map(q=>X(q.x)+','+Y(q.v)).join('L')}Z" fill="#E9DDF3" opacity=".75"/>`)}
  if(o.band){const p=o.band.pts;g.add(`<path d="M${p.map(q=>X(q.x)+','+Y(q.hi)).join('L')}L${p.slice().reverse().map(q=>X(q.x)+','+Y(q.lo)).join('L')}Z" fill="${o.band.fill||'var(--band)'}" stroke="${o.band.stroke||'none'}" stroke-width=".7" opacity="${o.band.op||1}"/>`)}
  o.series.forEach(s=>{if(!s.pts.length)return;g.add(`<path d="M${s.pts.map(p=>X(p.x)+','+Y(p.v)).join('L')}" fill="none" stroke="${s.color}" stroke-width="${s.w||2.5}" ${s.dash?`stroke-dasharray="${s.dash}"`:''} stroke-linejoin="round" stroke-linecap="round"/>`)});
  let labs=o.series.filter(s=>s.label&&s.pts.length).map(s=>{const p=s.pts[s.pts.length-1];return {t:s.label,c:s.lc||s.color,x:X(p.x),y:Y(p.v)}}).sort((a,b)=>a.y-b.y);
  for(let i=1;i<labs.length;i++)if(labs[i].y-labs[i-1].y<14)labs[i].y=labs[i-1].y+14;
  labs.forEach(l=>g.add(`<text class="lab" x="${l.x+7}" y="${l.y+4}" fill="${l.c}">${l.t}</text>`));
  g.add(`<line class="hl" x1="0" x2="0" y1="${T}" y2="${H-B}" stroke="#111" stroke-width="1" opacity="0"/>`);
  el.innerHTML=g.end()+(o.tip?'<div class="tip"></div>':'');
  if(!o.tip)return;
  const tip=el.querySelector('.tip'),sv=el.querySelector('svg'),hl=el.querySelector('.hl');
  sv.addEventListener('mousemove',e=>{const r=sv.getBoundingClientRect(),px=(e.clientX-r.left)/r.width*W;let m=Math.round(x0+(px-L)/(W-L-R)*(x1-x0));if(m<x0||m>x1){tip.style.display='none';hl.setAttribute('opacity',0);return}
    const rows=o.tip(m);if(!rows||!rows.length){tip.style.display='none';hl.setAttribute('opacity',0);return}
    hl.setAttribute('x1',X(m));hl.setAttribute('x2',X(m));hl.setAttribute('opacity',.35);
    tip.innerHTML=`<b>${MON[m%12]} ${Math.floor(m/12)}</b><br>`+rows.join('<br>');tip.style.display='block';
    const tx=(X(m)/W)*r.width;tip.style.left=Math.min(tx+14,r.width-250)+'px';tip.style.top='20px'});
  sv.addEventListener('mouseleave',()=>{tip.style.display='none';hl.setAttribute('opacity',0)});
}
const P=(arr,from)=>arr.filter(p=>!from||mi(p.d)>=mi(from)).map(p=>({x:mi(p.d),v:p.v}));
const split=pts=>[pts.filter(p=>p.x<=QI),pts.filter(p=>p.x>=QI)];
function table(id,head,rows){document.getElementById(id).innerHTML='<table><thead><tr>'+head.map(h=>`<th>${h}</th>`).join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>`<td>${c}</td>`).join('')+'</tr>').join('')+'</tbody></table>'}
const DOT=c=>`<span style="color:${c}">●</span>`;

/* rates: total change, compound annual rate, latest year vs year before (the second derivative) */
function rates(k){
  if(AGE==='young'){const g=(D.age[k]||{}).y;if(!g)return null;const n=g.H.length-1,b=g.q.indexOf('2022-Q4');if(b<0||n-b<8)return null;
    const yrs=(n-b)/4,f=(arr)=>({tot:(arr[n]/arr[b]-1)*100,cagr:(Math.pow(arr[n]/arr[b],1/yrs)-1)*100,rec:(arr[n]/arr[n-4]-1)*100,pri:(arr[n-4]/arr[n-8]-1)*100});
    return {yrs,H:f(g.H),R:f(g.R),thru:qll(g.q[n]),small:g.nH<400,n:g.nH}}
  const a=D.areas[k],v=(arr,m)=>{const p=arr.find(p=>mi(p.d)===m);return p?p.v:null},yrs=(QI-B0)/12;
  const f=arr=>({tot:(v(arr,QI)/100-1)*100,cagr:(Math.pow(v(arr,QI)/100,1/yrs)-1)*100,rec:(v(arr,QI)/v(arr,QI-12)-1)*100,pri:(v(arr,QI-12)/v(arr,QI-24)-1)*100});
  return {yrs,H:f(a.idxH),R:f(a.idxR),thru:mll(QL)}}
function direction(r){const d=r.rec-r.pri;
  if(r.rec<0&&r.pri>=0)return ['Turned to decline','dn'];if(r.rec>=0&&r.pri<0)return ['Turned to growth','up'];
  if(Math.abs(d)<0.5)return [r.rec<0?'Declining at a steady rate':'Growing at a steady rate',''];
  if(r.rec<0)return d<0?['Decline accelerating','dn']:['Decline slowing','up'];
  return d>0?['Growth accelerating','up']:['Growth slowing','dn']}
function ratesTable(){const rows=SEL.map(k=>{const r=rates(k);if(!r)return `<tr><td><i style="background:${colOf(k)}"></i>${SHORT[k]}</td><td colspan="6">No age detail published</td></tr>`;const d=direction(r.H);
    return `<tr><td><i style="background:${colOf(k)}"></i>${SHORT[k]}</td><td>${sg(r.H.tot,0)}%</td><td><b>${sg(r.H.cagr,1)}%</b></td><td>${sg(r.H.rec,1)}%</td><td>${sg(r.H.pri,1)}%</td><td class="dir ${d[1]}">${d[0]}</td><td>${sg(r.R.cagr,1)}%</td></tr>`}).join('');
  $('#rates').innerHTML=`<thead><tr><th>${AGE==='young'?'Ages 22 to 24':'Place'}</th><th>AI-exposed jobs since ${AGE==='young'?'2022':'Nov 2022'}</th><th>Per year</th><th>Latest 12 months</th><th>12 months before</th><th>Direction</th><th>All other jobs, per year</th></tr></thead><tbody>${rows}</tbody>`}
function headline(){const k=A0(),r=rates(k),who=AGE==='young'?'held by 22-to-24-year-olds ':'';
  if(!r){$('#find').textContent='No age detail is published for '+SHORT[k];$('#lede1').textContent='';return}
  const h=r.H,d=direction(h),verb=h.cagr<-0.3?'declined':h.cagr>0.3?'grown':'held steady';
  $('#find').textContent=verb==='held steady'?`Through the models' lens, ${IN[k]}: jobs ${who}in the industries rated most exposed to AI have held steady for ${fx(r.yrs,1)} years`:`Through the models' lens, ${IN[k]}: jobs ${who}in the industries rated most exposed to AI have ${verb} at a rate of ${fx(Math.abs(h.cagr),1)}% per year over the past ${fx(r.yrs,1)} years`;
  const dtxt={'Decline accelerating':'The decline is accelerating','Decline slowing':'The decline is slowing','Growth accelerating':'The growth is accelerating','Growth slowing':'The growth is slowing','Turned to decline':'Growth has turned to decline','Turned to growth':'Decline has turned to growth'}[d[0]]||'The rate has been steady';
  $('#lede1').innerHTML=`That is ${fx(Math.abs(h.tot),0)}% ${h.tot<0?'lower':'higher'} than ${AGE==='young'?'in 2022':'November 2022'}. ${dtxt}: ${sg(h.rec,1)}% in the latest twelve months against ${sg(h.pri,1)}% in the twelve months before. All other jobs changed ${sg(r.R.cagr,1)}% per year.${r.small?` This rests on about ${r.n.toLocaleString()} jobs, so treat it with caution.`:''}`}

function hero(){const k=A0(),a=D.areas[k],multi=SEL.length>1;
  if(multi){const ser=[];let lastx=null;
    SEL.forEach(s=>{const c=colOf(s);
      if(AGE==='young'){const g=(D.age[s]||{}).y;if(!g)return;ser.push({color:c,pts:g.q.map((q,i)=>({x:qi(q),v:g.H[i]/g.R[i]*100})),w:3,label:LBL(s)})}
      else{const b=D.areas[s],rel=P(b.rel,'2022-11'),[m,n]=split(rel),last=rel[rel.length-1];lastx=last.x;
        ser.push({color:c,pts:[{x:last.x,v:last.v}].concat(b.proj.map(p=>({x:mi(p.d),v:p.v}))),w:1.6,dash:'1 4',label:LBL(s)},{color:c,pts:m,w:3},{color:c,pts:n,w:3,dash:'5 4'})}});
    lineChart('c1',{h:460,ref:100,series:ser,right:120,vline:AGE==='young'?null:lastx,vlabel:'projection',
      tip:m=>SEL.map(s=>{if(AGE==='young'){const g=(D.age[s]||{}).y;if(!g)return '';const i=g.q.findIndex(q=>Math.abs(qi(q)-m)<=1);return i<0?'':`${DOT(colOf(s))} ${LBL(s)}: ${fx(g.H[i]/g.R[i]*100,1)}`}
        const b=D.areas[s],p=b.rel.find(p=>mi(p.d)===m)||b.proj.find(p=>mi(p.d)===m);return p?`${DOT(colOf(s))} ${LBL(s)}: ${fx(p.v,1)}${m>mi(CL)?' (proj.)':m>QI?' (est.)':''}`:''}).filter(Boolean)});
    $('#cap1').textContent=(AGE==='young'?'Jobs held by 22-to-24-year-olds in AI-exposed industries, relative to their jobs in all other industries (':'Jobs in AI-exposed industries relative to all other jobs (November')+' 2022 = 100)';
    $('#lg1').innerHTML=SEL.map(s=>`<span><i class="line" style="background:${colOf(s)}"></i>${SHORT[s]}</span>`).join('')+(AGE==='young'?'':'<span><i class="dash"></i>Current estimate</span><span><i class="dash" style="border-top-style:dotted"></i>Projection</span>');
    $('#sub1').innerHTML=`One line per place. Below 100 means AI-exposed jobs have fallen behind the place's other jobs; above 100 means they have pulled ahead. Select a single place to see both kinds of work and the range of likely outcomes.`;
    const ds=AGE==='young'?null:D.areas[k].rel.filter(p=>mi(p.d)>=B0&&((+p.d.slice(5,7))%6===0||p.d===CL||p.d==='2022-11')).map(p=>p.d);
    if(ds)table('t1',['Month'].concat(SEL.map(s=>SHORT[s])),ds.map(d=>[ml(d)+(mi(d)>QI?' (est.)':'')].concat(SEL.map(s=>fx(at(D.areas[s].rel,d),1)))));else $('#t1').innerHTML='';return}
  if(AGE==='young'){const g=(D.age[k]||{}).y;
    if(!g){$('#c1').innerHTML='';$('#cap1').textContent='';$('#sub1').textContent='';$('#lg1').innerHTML='';$('#t1').innerHTML='';return}
    const H=g.q.map((q,i)=>({x:qi(q),v:g.H[i]})),R=g.q.map((q,i)=>({x:qi(q),v:g.R[i]})),lastq=g.q[g.q.length-1];
    lineChart('c1',{h:440,ref:100,series:[{color:'var(--s574)',pts:R,w:3,label:'All other'},{color:'var(--s75)',pts:H,w:3.5,label:'AI-exposed'}],gap:{a:H,b:R},right:130,tip:m=>{const i=g.q.findIndex(q=>Math.abs(qi(q)-m)<=1);return i<0?[]:[`${DOT('var(--s75)')} AI-exposed: ${fx(g.H[i],1)}`,`${DOT('var(--s574)')} All other: ${fx(g.R[i],1)}`,ql(g.q[i])+', measured']}});
    $('#cap1').textContent=`Jobs held by workers aged 22 to 24 in ${IN[k]}: AI-exposed industries and all other industries (2022 = 100)`;
    $('#lg1').innerHTML=`<span><i class="line" style="background:var(--s75)"></i>Jobs in AI-exposed industries</span><span><i class="line" style="background:var(--s574)"></i>Jobs in all other industries</span><span><i class="gapsw"></i>The shift</span>`;
    $('#sub1').innerHTML=`Measured through the ${qll(lastq)}; no estimate or projection for this view. Four-quarter average.`;
    table('t1',['Quarter','AI-exposed industries','All other industries'],g.q.map((q,i)=>[ql(q),fx(g.H[i],1),fx(g.R[i],1)]));return}
  const h=P(a.idxH),r=P(a.idxR),[hm,hn]=split(h),[rm,rn]=split(r),last=h[h.length-1],lastR=r[r.length-1];
  const pr=[{x:lastR.x,v:lastR.v}].concat(a.projR.map((v,i)=>({x:lastR.x+i+1,v})));
  const K=(v,i)=>a.projR[i]*v/100, ph=[{x:last.x,v:last.v}].concat(a.proj.map((p,i)=>({x:mi(p.d),v:K(p.v,i)}))),bd=[{x:last.x,lo:last.v,hi:last.v}].concat(a.proj.map((p,i)=>({x:mi(p.d),lo:K(p.lo,i),hi:K(p.hi,i)})));
  lineChart('c1',{h:440,ref:100,series:[{color:'var(--s574)',pts:pr,w:1.5,dash:'1 4',label:'All other'},{color:'var(--purple-deep)',pts:ph,w:2.2,label:'AI-exposed'},{color:'var(--s574)',pts:rm,w:3},{color:'var(--s574)',pts:rn,w:3,dash:'5 4'},{color:'var(--s75)',pts:hm,w:3.5},{color:'var(--s75)',pts:hn,w:3.5,dash:'5 4'}],gap:{a:h,b:r},band:{pts:bd,fill:'var(--band)',stroke:'var(--purple)'},right:130,vline:last.x,vlabel:'projection',
    tip:m=>{const x=a.idxH.find(p=>mi(p.d)===m);if(x){const y=a.idxR.find(p=>mi(p.d)===m);return [`${DOT('var(--s75)')} AI-exposed: ${fx(x.v,1)}`,`${DOT('var(--s574)')} All other: ${fx(y.v,1)}`,m>QI?'Current estimate':'Measured']}
      const i=m-last.x-1,p=a.proj[i];return p?[`${DOT('var(--purple-deep)')} AI-exposed: ${fx(K(p.v,i),1)} (range ${fx(K(p.lo,i),1)} to ${fx(K(p.hi,i),1)})`,`${DOT('var(--s574)')} All other: ${fx(a.projR[i],1)}`,'Projection']:[]}});
  $('#cap1').textContent=`Private-sector jobs in ${IN[k]}: AI-exposed industries and all other industries (November 2022 = 100)`;
  $('#lg1').innerHTML=`<span><i class="line" style="background:var(--s75)"></i>Jobs in AI-exposed industries</span><span><i class="line" style="background:var(--s574)"></i>Jobs in all other industries</span><span><i class="gapsw"></i>The shift</span><span><i class="dash"></i>Current estimate</span><span><i class="bandsw"></i>Projection, range of likely outcomes</span>`;
  const top=a.inds.slice().sort((x,y)=>Math.abs(y.sh*y.chg)-Math.abs(x.sh*x.chg))[0],dc=/^51(8R|RR)$/.test(top.c)?', the category that includes data centers':'';
  $('#sub1').innerHTML=`Solid lines are measured through ${mll(QL)}; dashed lines are a current estimate through ${mll(CL)}. The biggest single mover is ${top.n.toLowerCase()}${dc} (${sg(top.chg,0)}%). ${a.coverage<95?`Public records cover about ${fx(a.coverage,0)}% of this county's private jobs; the rest are withheld to protect individual employers.`:''} ${a.now_rmse>2.5?'This county is small enough that the estimate and projection are rough, which is why the shaded range is wide.':''}`;
  const rows=a.idxH.filter(p=>(+p.d.slice(5,7))%6===0||p.d===CL||p.d==='2022-11').map(p=>[ml(p.d),mi(p.d)>QI?'Current estimate':'Measured',fx(p.v,1),fx(at(a.idxR,p.d),1),'']);
  a.proj.forEach((p,i)=>{if((i+1)%6===0)rows.push([ml(p.d),'Projection',fx(K(p.v,i),1),fx(a.projR[i],1),fx(K(p.lo,i),1)+' to '+fx(K(p.hi,i),1)])});
  table('t1',['Month','Kind','AI-exposed industries','All other industries','Range for AI-exposed'],rows)}

/* map: Oregon counties as slabs that rise or sink */
const M=D.map;let mapT=1,playing=null;
function mix(a,b,t){return '#'+[0,1,2].map(i=>Math.round(parseInt(a.substr(1+i*2,2),16)*(1-t)+parseInt(b.substr(1+i*2,2),16)*t).toString(16).padStart(2,'0')).join('')}
function colorFor(v){const t=Math.max(-1,Math.min(1,v/20));return t<0?mix('#DCD3E6','#500082',-t):mix('#DCD3E6','#00909A',t)}
let mapSq=0.55;
let CG=null;
function cartoGeo(){if(CG)return CG;
  const N=Object.keys(M.geo).map(fp=>{const pts=M.geo[fp],c=M.counties[fp]||{};let a=0;for(let i=0;i<pts.length;i++){const p=pts[i],q=pts[(i+1)%pts.length];a+=p[0]*q[1]-q[0]*p[1]}
    const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]);return {fp,pts,area:Math.abs(a)/2,cx:(Math.min(...xs)+Math.max(...xs))/2,cy:(Math.min(...ys)+Math.max(...ys))/2,w:Math.max(...xs)-Math.min(...xs),h:Math.max(...ys)-Math.min(...ys),wt:c.key?1.45:(c.ok?1:0.5)}});
  // spread the centres: blend true position with rank order on each axis, so crowded areas open up but west-east and north-south order hold
  const x0=Math.min(...N.map(n=>n.cx)),x1=Math.max(...N.map(n=>n.cx)),y0=Math.min(...N.map(n=>n.cy)),y1=Math.max(...N.map(n=>n.cy)),B=0.62;
  [...N].sort((a,b)=>a.cx-b.cx).forEach((n,i)=>{n.tx=(1-B)*n.cx+B*(x0+(x1-x0)*i/(N.length-1))});
  [...N].sort((a,b)=>a.cy-b.cy).forEach((n,i)=>{n.ty=(1-B)*n.cy+B*(y0+(y1-y0)*i/(N.length-1))});
  const mean=avg(N.map(n=>n.area));N.forEach(n=>{n.t=Math.pow(n.area/mean,0.22)*n.wt});
  const fill=1.5*(x1-x0)*(y1-y0)/N.reduce((a,n)=>a+n.t*(n.w*n.h/n.area),0);
  N.forEach(n=>{n.s=Math.sqrt(fill*n.t/n.area);n.hw=n.w*n.s/2+0.03;n.hh=n.h*n.s/2+0.03;n.x=n.tx=x0+(n.tx-x0)*1.15;n.y=n.ty});
  for(let it=0;it<600;it++){const pull=it<520?0.02:0;
    for(let i=0;i<N.length;i++)for(let j=i+1;j<N.length;j++){const a=N[i],b=N[j],dx=b.x-a.x,dy=b.y-a.y,ox=a.hw+b.hw-Math.abs(dx),oy=a.hh+b.hh-Math.abs(dy);
      if(ox>0&&oy>0){if(ox<oy*1.35){const m=ox/4*(dx<0?-1:1);a.x-=m;b.x+=m}else{const m=oy/4*(dy<0?-1:1);a.y-=m;b.y+=m}}}
    if(pull)N.forEach(n=>{n.x+=(n.tx-n.x)*pull;n.y+=(n.ty-n.y)*pull})}
  CG={};N.forEach(n=>{CG[n.fp]=n.pts.map(p=>[n.x+(p[0]-n.cx)*n.s,n.y+(p[1]-n.cy)*n.s])});return CG}
function drawMap(){if(!M)return;const G=cartoGeo();const n=M.dates.length-1,f=mapT*n,i0=Math.floor(f),i1=Math.min(n,i0+1),w=f-i0;
  const W=1040,H=700,ex=mapSq/0.55,e=0.0062*ex;
  let gx=[],gy=[];Object.values(G).forEach(pts=>pts.forEach(p=>{gx.push(p[0]);gy.push(p[1])}));
  const x0=Math.min(...gx),x1=Math.max(...gx),y0=Math.min(...gy),y1=Math.max(...gy);
  const S=Math.min((W-200)/(x1-x0),(H-150)/(y1-y0)),cxs=W/2,cys=H/2+26,gxc=(x0+x1)/2,gyc=(y0+y1)/2;
  const pr=(x,y,p)=>[(cxs+S*(x-gxc)*p).toFixed(1),(cys-S*(y-gyc)*p).toFixed(1)];
  const poly=(pts,p)=>pts.map(q=>pr(q[0],q[1],p)).join(' ');
  const items=Object.keys(G).map(fp=>{const c=M.counties[fp]||{},pts=G[fp],cx=avg(pts.map(p=>p[0])),cy=avg(pts.map(p=>p[1]));
    let v=null;if(c.ok)v=c.v[i0]*(1-w)+c.v[i1]*w;const vv=v==null?0:Math.max(-16,Math.min(40,v));
    return {fp,c,pts,cx,cy,v,vv,p:1+vv*e,r:Math.hypot(cx-gxc,cy-gyc),sel:c.key&&SEL.includes(c.key)}});
  const g=svg(W,H),tipOf=it=>`${it.c.name||''}: ${it.v==null?'too few AI-exposed jobs in public records to show':sg(it.v,1)+'% relative to other jobs since Nov 2022'}`;
  // frame at ground level
  {const a=pr(x0,y1,1),b=pr(x1,y0,1),m=26;g.add(`<rect x="${+a[0]-m}" y="${+a[1]-m}" width="${b[0]-a[0]+2*m}" height="${b[1]-a[1]+2*m}" fill="#F6F4F8" stroke="#111" stroke-width="1.6"/>`)}
  // ground: counties with no figure, and the openings of the holes
  items.filter(it=>it.vv<=0).forEach(it=>{const top=it.v==null?'#E6E6E6':colorFor(it.v);
    if(it.v==null||it.vv>-0.05){g.add(`<g><title>${tipOf(it)}</title><polygon points="${poly(it.pts,1)}" fill="${top}" stroke="#fff" stroke-width=".8"/></g>`);return}
    const wall=mix(top,'#000000',.5),id='h'+it.fp;
    g.add(`<g><title>${tipOf(it)}</title><clipPath id="${id}"><polygon points="${poly(it.pts,1)}"/></clipPath><polygon points="${poly(it.pts,1)}" fill="${wall}"/><polygon points="${poly(it.pts,it.p)}" fill="${top}" stroke="${mix(top,'#000000',.6)}" stroke-width="1" clip-path="url(#${id})"/><polygon points="${poly(it.pts,1)}" fill="none" stroke="${it.sel?'#111':'#fff'}" stroke-width="${it.sel?2.2:.8}"/></g>`)});
  // towers: outer ones first, so nearer-the-centre towers lean over them
  items.filter(it=>it.vv>0).sort((a,b)=>b.r-a.r).forEach(it=>{const top=colorFor(it.v),wall=mix(top,'#000000',.32);let s=`<g><title>${tipOf(it)}</title>`;
    if(it.vv>0.05){const P_=it.pts;for(let i=0;i<P_.length;i++){const a=P_[i],b=P_[(i+1)%P_.length];
      s+=`<polygon points="${pr(a[0],a[1],1)} ${pr(b[0],b[1],1)} ${pr(b[0],b[1],it.p)} ${pr(a[0],a[1],it.p)}" fill="${wall}" stroke="${wall}" stroke-width=".6"/>`}}
    s+=`<polygon points="${poly(it.pts,it.p)}" fill="${top}" stroke="${it.sel?'#111':'#fff'}" stroke-width="${it.sel?2.2:.8}"/>`;g.add(s+'</g>')});
  items.filter(it=>!it.c.key&&it.c.name).forEach(it=>{const c=pr(it.cx,it.cy,it.p);g.add(`<text x="${c[0]}" y="${+c[1]+3}" text-anchor="middle" style="font:400 9px var(--body);fill:#333;paint-order:stroke;stroke:rgba(255,255,255,.75);stroke-width:2px;pointer-events:none">${it.c.name.replace(' County','')}</text>`)});
  items.filter(it=>it.c.key).forEach(it=>{const c=pr(it.cx,it.cy,it.p),nm=(it.c.name||'').replace(' County','').replace(', WA',''),dk=it.v!=null&&Math.abs(it.v)>9;
    g.add(`<text x="${c[0]}" y="${+c[1]+4}" text-anchor="middle" style="font:600 11px var(--body);fill:${dk?'#fff':'#111'};paint-order:stroke;stroke:${dk?'rgba(0,0,0,.35)':'rgba(255,255,255,.7)'};stroke-width:2.5px;pointer-events:none">${nm}</text>`)});
  [-20,-10,0,10,20].forEach((v,i)=>g.add(`<rect x="${W-250+i*40}" y="24" width="40" height="12" fill="${colorFor(v)}"/><text class="ax" x="${W-230+i*40}" y="52" text-anchor="middle">${sg(v,0)}%</text>`));
  g.add(`<text class="ax" x="${W-250}" y="16">AI-exposed jobs relative to other jobs</text><text class="ax" x="24" y="20">Ground level: November 2022</text><text class="ax" x="24" y="38">Tower: pulled ahead. Hole: fell behind.</text>`);
  g.add(`<line x1="44" y1="${H-30}" x2="44" y2="${H-66}" stroke="#111" stroke-width="2"/><polygon points="44,${H-72} 39,${H-62} 49,${H-62}" fill="#111"/><text class="ax" x="44" y="${H-78}" text-anchor="middle" style="font-weight:700;fill:#111">N</text>`);
  $('#mapbox').innerHTML=g.end();
  const d=M.dates[Math.round(f)];$('#mapd').textContent=ml(d)+(Math.round(f)>=M.measured?' (est.)':'')}
function playMap(){if(playing){cancelAnimationFrame(playing);playing=null;$('#play').textContent='Play';return}
  if(mapT>=1)mapT=0;$('#play').textContent='Pause';let t0=null,start=mapT;
  const step=ts=>{if(t0==null)t0=ts;mapT=Math.min(1,start+(ts-t0)/18000);$('#mapt').value=mapT;drawMap();if(mapT<1)playing=requestAnimationFrame(step);else{playing=null;$('#play').textContent='Play'}};
  playing=requestAnimationFrame(step)}

function c4(){const k=A0(),a=D.areas[k],rows=a.inds,W=1040,rh=44,L=380,R=40,T=26,H=T+rows.length*rh+8;
  const vs=rows.flatMap(r=>[r.chg,r.us]).filter(v=>v!=null),lo=Math.max(-100,Math.min(-5,...vs)),hi=Math.min(120,Math.max(5,...vs)),tk=nice(lo,hi,6),a0=tk[0],a1=tk[tk.length-1],X=v=>L+(Math.max(a0,Math.min(a1,v))-a0)/(a1-a0)*(W-L-R);
  const g=svg(W,H);tk.forEach(v=>g.add(`<line class="grid" x1="${X(v)}" x2="${X(v)}" y1="${T-6}" y2="${H-6}"/><text class="ax" x="${X(v)}" y="14" text-anchor="middle">${sg(v,0)}%</text>`));
  g.add(`<line x1="${X(0)}" x2="${X(0)}" y1="${T-6}" y2="${H-6}" stroke="#111"/>`);
  rows.forEach((r,i)=>{const y=T+i*rh;const nm=r.n.length>52?r.n.slice(0,50)+'…':r.n;
    g.add(`<g class="barrow"><text x="${L-10}" y="${y+20}" text-anchor="end" style="font-weight:600">${nm}</text>`);
    g.add(`<rect x="${Math.min(X(0),X(r.chg))}" y="${y+4}" width="${Math.abs(X(r.chg)-X(0))}" height="15" fill="var(--s75)"><title>${r.n}: ${sg(r.chg,1)}% (${fx(r.sh,1)}% of local jobs in Nov 2022)</title></rect>`);
    if(k!=='US'&&r.us!=null)g.add(`<rect x="${Math.min(X(0),X(r.us))}" y="${y+21}" width="${Math.abs(X(r.us)-X(0))}" height="11" fill="#999"><title>United States: ${sg(r.us,1)}%</title></rect>`);
    g.add('</g>')});
  $('#c4').innerHTML=g.end();
  const yrs=(QI-B0)/12,cg=v=>v==null?'':sg((Math.pow(1+v/100,1/yrs)-1)*100,1)+'%';
  table('t4',['Industry','Typical jobs','Share of local jobs, Nov 2022',SHORT[k]+', change since Nov 2022',SHORT[k]+', per year','United States, change since Nov 2022'],rows.map(r=>[r.n,`<span style="font-size:12px;color:var(--ink2)">${r.ex||''}</span>`,fx(r.sh,1)+'%',sg(r.chg,1)+'%',cg(r.chg),r.us==null?'':sg(r.us,1)+'%']))}
function mini(){const k=A0(),a=D.areas[k],xs=D.meta.ts_dates.map(mi),box=$('#mini');box.innerHTML='';
  const others=SEL.slice(1).filter(s=>s!=='US');
  a.inds.forEach(r=>{const ser=[];if(r.ts_us&&k!=='US'&&!SEL.includes('US'))ser.push({color:'#999',pts:r.ts_us.map((v,i)=>({x:xs[i],v})).filter(p=>p.v!=null),w:1.6});
    SEL.forEach(s=>{const rr=s===k?r:(s==='US'?{ts:r.ts_us}:D.areas[s].inds.find(x=>x.c===r.c));if(rr&&rr.ts)ser.push({color:s===k&&SEL.length===1?'var(--s75)':colOf(s),pts:rr.ts.map((v,i)=>({x:xs[i],v})).filter(p=>p.v!=null),w:s===k?2.8:1.8})});
    const vs=ser.flatMap(q=>q.pts.map(p=>p.v)).concat([100]);let lo=Math.min(...vs),hi=Math.max(...vs);if(hi-lo<12){const m=(hi+lo)/2;lo=m-6;hi=m+6}lo=Math.floor((lo-1)/5)*5;hi=Math.ceil((hi+1)/5)*5;
    const d=document.createElement('div');d.innerHTML=`<h4>${r.n}</h4><div class="chart"></div>${r.ex?`<p class="ex">Typical jobs: ${r.ex}.</p>`:''}`;box.appendChild(d);
    lineChart(d.querySelector('.chart'),{W:300,h:170,L:34,right:8,T:8,B:22,ref:100,yr:[lo,hi],nt:4,yy:true,series:ser})});
  $('#lgk').innerHTML=(SEL.length===1?`<span><i class="line" style="background:var(--s75)"></i>${SHORT[k]}</span>`:SEL.map(s=>`<span><i class="line" style="background:${colOf(s)}"></i>${SHORT[s]}</span>`).join(''))+(k!=='US'&&!SEL.includes('US')?'<span><i class="line" style="background:#999"></i>United States</span>':'')+'<span>Each panel has its own scale, so check the numbers at left before comparing panels. The dark line marks 100.</span>'}
function c5(){const ks=[...new Set(SEL.concat(SEL.length===1?['OR','US']:[]))],col=k=>SEL.length===1?(k===A0()?'var(--purple)':k==='OR'?'var(--s14)':'#111'):colOf(k);
  lineChart('c5',{floor0:true,h:320,series:ks.map(k=>({color:col(k),pts:P(D.areas[k].dis),w:k===A0()?3.5:2,label:LBL(k)})),yf:v=>v+'%',tip:m=>ks.map(k=>{const p=D.areas[k].dis.find(p=>mi(p.d)===m);return p?`${DOT(col(k))} ${LBL(k)}: ${fx(p.v,1)}%`:''}).filter(Boolean)});
  $('#lg5').innerHTML=ks.map(k=>`<span><i class="line" style="background:${col(k)}"></i>${SHORT[k]}</span>`).join('');
  const ds=D.areas.US.dis.filter(p=>(+p.d.slice(5,7))%6===0).map(p=>p.d);table('t5',['Month'].concat(ks.map(k=>SHORT[k])),ds.map(d=>[ml(d)].concat(ks.map(k=>fx(at(D.areas[k].dis,d),2)+'%'))))}
function c6(){const b=D.btos,dx=d=>mi(d)+((+d.slice(8,10))-1)/30,S=arr=>arr.map(p=>({x:dx(p.d),v:p.v}));
  const band=b.or_now.map(p=>({x:dx(p.d),lo:p.v-1.645*p.se,hi:p.v+1.645*p.se}));
  lineChart('c6',{h:320,series:[{color:'var(--ink)',pts:S(b.us_now),w:3,label:'United States'},{color:'var(--s14)',pts:S(b.or_now),w:3,label:'Oregon'}],band:{pts:band,fill:'#F4E7C8',op:.7},yf:v=>v+'%',
   tip:m=>{const f=arr=>arr.filter(p=>mi(p.d)===m).pop();const u=f(b.us_now),o=f(b.or_now);return u?[`${DOT('var(--s14)')} Oregon: ${fx(o.v,1)}% (±${fx(1.645*o.se,1)})`,`● United States: ${fx(u.v,1)}%`]:[]}});
  table('t6',['Survey period ending','Oregon, used AI','Oregon, margin of error','Oregon, expect to in six months','United States, used AI','United States, expect to in six months'],b.us_now.filter((p,i)=>i%2===0||i===b.us_now.length-1).map(p=>{const o=b.or_now.find(q=>q.d===p.d)||{},on=b.or_next.find(q=>q.d===p.d)||{},un=b.us_next.find(q=>q.d===p.d)||{};return [p.d,fx(o.v,1)+'%','±'+fx(1.645*o.se,1),fx(on.v,1)+'%',fx(p.v,1)+'%',fx(un.v,1)+'%']}))}
const shortS=n=>n.replace('Professional, scientific and technical services','Professional and technical').replace(' and social assistance','').replace(', rental and leasing','').replace(' (private)','').replace('Administrative and support services','Administrative support').replace('Arts, entertainment and recreation','Arts and recreation').replace('Accommodation and food services','Food and lodging').replace('Transportation and warehousing','Transportation');
function sectors(){const k=A0(),b=D.btos,all=b.sectors.filter(s=>s[k]!=null&&s[k+'_w']>0),tw=all.reduce((s,p)=>s+p[k+'_w'],0);return {k,all,tw,pts:all.filter(p=>p[k+'_w']/tw>=0.008)}}
function c7(){const {k,all,pts,tw}=sectors(),b=D.btos,sc=b.scen,now=sc.now,z=1.2816,W=1040,H=460,L=56,R=30,T=16,B=44;$('#scv').textContent=SC+'%';
  if(!pts.length){$('#c7').innerHTML='';$('#sectxt').textContent='';return}
  const mv=(p,S_)=>{const x1=Math.min(95,p.adopt*S_/now),d=x1-p.adopt,b_=p.b==null?sc.b:p.b,e_=p.bse==null?sc.se:p.bse;return {x1,d,eff:b_*d,err:z*e_*d,y1:p[k]+b_*d,lo:p[k]+(b_-z*e_)*d,hi:p[k]+(b_+z*e_)*d}};
  const smax=+$('#scs').max,ext=pts.flatMap(p=>{const m=mv(p,smax);return [p[k],m.lo,m.hi]}),tx=nice(10,100,9),ty=nice(Math.min(...ext,-1)-.3,Math.max(...ext,1)+.3,7);
  const X=v=>L+(v-tx[0])/(tx[tx.length-1]-tx[0])*(W-L-R),Y=v=>T+(ty[ty.length-1]-v)/(ty[ty.length-1]-ty[0])*(H-T-B),wm=Math.max(...pts.map(p=>p[k+'_w'])),moved=SC>Math.round(now);
  const g=svg(W,H);ty.forEach(v=>g.add(`<line class="grid" x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}"/><text class="ax" x="${L-8}" y="${Y(v)+4}" text-anchor="end">${sg(v,0)}%</text>`));
  tx.forEach(v=>g.add(`<line class="grid" x1="${X(v)}" x2="${X(v)}" y1="${T}" y2="${H-B}"/><text class="ax" x="${X(v)}" y="${H-B+16}" text-anchor="middle">${v}%</text>`));
  g.add(`<line x1="${L}" x2="${W-R}" y1="${Y(0)}" y2="${Y(0)}" stroke="#111"/><text class="ax" x="${(L+W-R)/2}" y="${H-6}" text-anchor="middle">Share of the sector's businesses using AI</text>`);
  const ord=pts.slice().sort((a,b)=>b[k+'_w']-a[k+'_w']),placed=[];
  ord.forEach(p=>{const r=6+22*Math.sqrt(p[k+'_w']/wm),m=mv(p,SC);
    if(moved){g.add(`<circle cx="${X(p.adopt)}" cy="${Y(p[k])}" r="${r}" fill="none" stroke="var(--ink2)" stroke-width="1" stroke-dasharray="3 3"/><line x1="${X(p.adopt)}" y1="${Y(p[k])}" x2="${X(m.x1)}" y2="${Y(m.y1)}" stroke="var(--ink2)" stroke-width="1" stroke-dasharray="2 3"/>`);
      g.add(`<line x1="${X(m.x1)}" x2="${X(m.x1)}" y1="${Y(m.lo)}" y2="${Y(m.hi)}" stroke="#111" stroke-width="1.5"/>`)}
    g.add(`<circle cx="${X(m.x1)}" cy="${Y(m.y1)}" r="${r}" fill="var(--s75)" fill-opacity=".3" stroke="var(--s75)" stroke-width="1.5"><title>${p.n}: ${fx(p.adopt,1)}% use AI today, jobs ${sg(p[k],1)}%${moved?`; assumed ${fx(m.x1,0)}%, implied jobs ${sg(m.y1,1)}% (range ${sg(m.lo,1)} to ${sg(m.hi,1)})`:''}</title></circle>`)});
  ord.forEach(p=>{const r=6+22*Math.sqrt(p[k+'_w']/wm),m=mv(p,SC),t=shortS(p.n),w=t.length*6.4;
    for(const y of [Y(m.y1)-r-5,Y(m.y1)+r+13]){const bx={x0:X(m.x1)-w/2,x1:X(m.x1)+w/2,y0:y-11,y1:y+3};
      if(bx.x0<L||bx.x1>W-4||bx.y0<T-4||bx.y1>H-B)continue;
      if(placed.some(q=>bx.x0<q.x1&&bx.x1>q.x0&&bx.y0<q.y1&&bx.y1>q.y0))continue;
      placed.push(bx);g.add(`<text class="ax" x="${X(m.x1)}" y="${y}" text-anchor="middle" style="fill:var(--ink)">${t}</text>`);break}});
  $('#c7').innerHTML=g.end();
  table('t7',['Sector','Businesses using AI today','Job growth today, '+SHORT[k]].concat(moved?['Assumed adoption','Implied job growth','Range']:[]),all.slice().sort((a,b)=>b.adopt-a.adopt).map(p=>{const m=mv(p,SC);return [p.n,fx(p.adopt,1)+'%',sg(p[k],1)+'%'].concat(moved?[fx(m.x1,0)+'%',sg(m.y1,1)+'%',sg(m.lo,1)+' to '+sg(m.hi,1)]:[])}));
  const c=b.corr[k],str=Math.abs(c.r)<.2?'almost no relationship':Math.abs(c.r)<.45?'a weak relationship':'a clear relationship';
  $('#sectxt').innerHTML=`Job growth is over the prior twelve months, ${IN[k]}. Today there is ${str} between a sector's AI adoption and its job growth here (correlation ${sg(c.r,2)}, where 0 is none and −1 is a perfect inverse).`;
  let cc=0,v2=0;all.forEach(p=>{const m=mv(p,SC),w=p[k+'_w']/tw;cc+=w*m.eff;v2+=(w*m.err)**2});const lo=cc-Math.sqrt(v2),hi=cc+Math.sqrt(v2);
  const mvd=ord.map(p=>({n:shortS(p.n),e:mv(p,SC).eff})).sort((a,b)=>a.e-b.e),dn=mvd.filter(x=>x.e<-0.05).slice(0,3).map(x=>x.n.toLowerCase()),up=mvd.filter(x=>x.e>0.05).reverse().slice(0,3).map(x=>x.n.toLowerCase());
  $('#sctxt').innerHTML=!moved?`This is where adoption stands today: ${fx(now,0)}% of U.S. businesses report using AI. Move the slider to the right to assume more businesses adopt it.`:`If <b>${SC}%</b> of U.S. businesses used AI, up from ${fx(now,0)}% today and with every sector rising in proportion, each circle moves right and follows its own record of the past ${sc.months||12} months. ${dn.length?`Sectors whose job growth fell as their adoption rose keep falling: ${dn.join(', ')}.`:''} ${up.length?`Sectors whose job growth rose keep rising: ${up.join(', ')}.`:''} Added up across ${IN[k]}'s mix, that implies a change in annual job growth of about <b>${sg(cc,1)} percentage points</b>, with a plausible range of ${sg(lo,1)} to ${sg(hi,1)}. ${lo<0&&hi>0?'The range includes zero: on today’s evidence, more adoption cannot be said to lower or raise local job growth overall.':''}`}
function texts(){const k=A0(),a=D.areas[k];$$('.an').forEach(e=>e.textContent=SHORT[k]);$$('.ql').forEach(e=>e.textContent=mll(QL));$$('.cl').forEach(e=>e.textContent=mll(CL));$$('.bl').forEach(e=>e.textContent=D.btos.latest);$$('.gen').forEach(e=>e.textContent=D.meta.generated);
  const aq=(D.age.OR||D.age.MULT||{}).y;$$('.aq').forEach(e=>e.textContent=aq?'the '+qll(aq.q[aq.q.length-1]):'');
  const gp=avg(a.gap.filter(p=>mi(p.d)<=QI).slice(-6).map(p=>p.v)),im=a.implied.length?avg(a.implied.slice(-6).map(p=>p.v)):null;
  $('#mixcall').innerHTML=k==='US'||im==null?`Across the United States, jobs in AI-exposed industries have grown ${fx(Math.abs(gp),1)} percentage points a year ${gp<0?'slower':'faster'} than all other jobs over the six months to ${mll(QL)}.`:`If every industry in ${IN[k]} had simply grown at its national rate, AI-exposed jobs would be growing ${sg(im,1)} percentage points a year relative to all other jobs. The measured figure is ${sg(gp,1)}. The difference, ${sg(gp-im,1)} points, is local: AI-exposed industries are ${gp<im?'doing worse':'doing better'} here than the same industries nationally.`;
  const st=a.proj_model==='straight trend',bt=a.bt[st?'1':'2'],bq=a.bt[st?'2':'1'];
  $('#headnote').innerHTML=`Slow changes can compound, so a straight trend and a curved trend are both tested against the past every month. Starting from each month since late 2022, each projects ahead using only what was known then. For ${IN[k]}, one year out the ${st?'straight':'curved'} trend typically missed by ${fx(bt['12'][0],1)}% and the ${st?'curved':'straight'} trend by ${fx(bq['12'][0],1)}%; two years out, by ${fx(bt['24'][0],1)}% and ${fx(bq['24'][0],1)}%. The one that tests better sets the projection and the shaded range, so the ${st?'straight':'curved'} trend is used here. If the other starts testing better, it takes over.`;
  $('#tunetxt').innerHTML=`For ${IN[k]}, the current estimate has typically missed the measured growth gap by about ${fx(a.now_rmse,1)} percentage points across ${a.now_n} past trials. That record is rebuilt from published history, which includes later revisions, so it is somewhat kinder than a live record would be. Each month's estimates are saved so that a live record accumulates.`}
function draw(){const flat=VIEW==='flat';$('#flatfig').hidden=!flat;$('#mapfig').hidden=flat;$('#barsfig').hidden=KV!=='bars';$('#timefig').hidden=KV!=='time';
  $$('#geo button').forEach(b=>{const on=SEL.includes(b.dataset.a);b.setAttribute('aria-pressed',on);b.style.boxShadow=on&&SEL.length>1?`inset 0 -4px 0 ${colOf(b.dataset.a)}`:''});
  texts();headline();if(flat){hero();ratesTable()}else drawMap();c4();if(KV==='time')mini();c5();c6();c7()}
$('#geo').innerHTML=D.meta.groups.concat([['Reference',['OR','US']]]).map(g=>`<div class="row"><b>${g[0]}</b><span class="seg" role="group" aria-label="${g[0]}">${g[1].map(k=>`<button data-a="${k}">${LBL(k)}</button>`).join('')}</span></div>`).join('');
$('#geo').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const k=b.dataset.a,i=SEL.indexOf(k);if(i<0)SEL.push(k);else if(SEL.length>1)SEL.splice(i,1);draw()});
[['#age',v=>AGE=v],['#view',v=>VIEW=v],['#kview',v=>KV=v]].forEach(([id,set])=>$(id).addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;set(b.dataset.v);$$(id+' button').forEach(x=>x.setAttribute('aria-pressed',x===b));draw()}));
$('#mapt').addEventListener('input',e=>{mapT=+e.target.value;drawMap()});$('#mapr').addEventListener('input',e=>{mapSq=+e.target.value/100;drawMap()});$('#play').addEventListener('click',playMap);
$('#scs').addEventListener('input',e=>{SC=+e.target.value;c7()});
document.addEventListener('click',e=>{const b=e.target.closest('.tbtn[data-t]');if(!b)return;const t=document.getElementById(b.dataset.t);t.hidden=!t.hidden;b.textContent=t.hidden?'Show table':'Hide table'});
if(location.hash==='#method'||location.hash==='#more'){const d=document.querySelector(location.hash);if(d)d.open=true}
$$('nav a').forEach(a=>a.addEventListener('click',()=>{const d=document.querySelector(a.getAttribute('href'));if(d&&d.tagName==='DETAILS')d.open=true}));
$('#scs').min=Math.round(D.btos.scen.now);$('#scs').max=Math.round(D.btos.scen.now*2);SC=Math.round(D.btos.scen.now);$('#scs').value=SC;draw();
</script></body></html>"""

html = HTML.replace('__CSS__', CSS + EXTRA_CSS).replace('__DATA__', json.dumps(D, separators=(',', ':'))).replace('__HOUSING__', housing_url).replace('__AUDIT__', audit_url)
os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
open(out_path, 'w').write(html)
print('wrote', out_path, len(html))

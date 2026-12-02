"""Builds jobs.html (Job Trends) for envisionpdxtrends.com from jobs_data.json.
All of the page's wording lives here. Styling is taken from the housing page so the two match.
Usage: python3 08_build_page.py data/jobs_data.json site_css.txt jobs.html ../index.html"""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
data_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'data', 'jobs_data.json')
css_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'site_css.txt')
out_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', 'jobs.html')
housing_url = sys.argv[4] if len(sys.argv) > 4 else '../index.html'
D = json.load(open(data_path))
# keep only what the page draws
KEEP = ('name', 'group', 'coverage', 'idxH', 'idxR', 'projR', 'rel', 'proj', 'proj_model', 'proj_curve', 'shape', 'bt', 'now_rmse', 'now_n',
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
#c3d{min-height:560px;border:1px solid var(--rule)}
#c3d .msg{padding:40px 20px;color:var(--ink2)}
h1.find{max-width:30ch}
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
<nav aria-label="Sections"><a href="#shift">The Shift</a><a href="#kinds">Kinds of Work</a><a href="#adoption">Adoption</a><a href="#more">More Detail</a><a href="#method">Method</a><a href="#about">About</a></nav>
</div></header>
<main id="top">
<div class="hero"><div class="eyebrow">How the nature of employment is shifting in Portland-area and Oregon counties &middot; 2022 to 2028</div>
<p class="welcome">The jobs side reflects Portland through the lens of the published methods being developed by Stanford, Yale, and Goldman Sachs. It is a mirror, updated each month, so that the electorate and the elected can ponder what they see and decide if they like it or want to opt for change.</p>
</div>

<section id="shift" style="border-top:0;margin-top:0;padding-top:0">
<h1 class="find"><span class="theme">Visualization Theme 1: The Shift</span><span id="find"></span></h1>
<p class="lede">Two kinds of work, both set to 100 when ChatGPT was released. The space between the lines is the shift.</p>
<div class="picker">
 <div id="geo"></div>
 <div class="row"><b>Workers</b><span class="seg" id="age" role="group" aria-label="Workers"><button data-v="all" aria-pressed="true">All ages</button><button data-v="young" aria-pressed="false">Ages 22 to 24</button></span>
 <b style="min-width:0;margin-left:14px">View</b><span class="seg" id="view" role="group" aria-label="View"><button data-v="flat" aria-pressed="true">One county</button><button data-v="3d" aria-pressed="false">All counties in 3D</button></span>
 <label id="cmpw"><input type="checkbox" id="cmp"> Compare with Oregon and the United States</label></div>
</div>
<figure id="flatfig"><figcaption id="cap1"></figcaption>
<div class="legend" id="lg1"></div>
<div class="chart" id="c1"></div>
<p class="cap" id="sub1"></p>
<div class="ctrl"><button class="tbtn" data-t="t1">Show table</button></div><div class="tw" id="t1" hidden></div></figure>
<figure id="d3fig" hidden><figcaption id="cap3d"></figcaption>
<div class="sub">Each ribbon is a county. Height is jobs in AI-exposed industries relative to all other jobs, where 100 is November 2022. Purple ribbons have fallen behind; teal ribbons have pulled ahead. Drag to rotate, scroll to zoom. Measured figures and current estimates only.</div>
<div id="c3d"></div></figure>
</section>

<section id="kinds"><h1><span class="theme">Visualization Theme 2: Kinds of Work</span>Which AI-exposed industries are changing most</h1>
<figure><figcaption>Change in jobs since November 2022, <span class="an"></span> compared with the same industry nationally</figcaption>
<div class="legend"><span><i style="background:var(--s75)"></i><span class="an"></span></span><span><i style="background:#999"></i>United States</span></div>
<div class="chart" id="c4"></div>
<p class="cap">The twelve largest AI-exposed industries in the county, ordered by size. Measured, twelve-month average through <span class="ql"></span>. "Other" rows hold jobs whose finer detail is withheld to protect individual employers.</p>
<div class="ctrl"><button class="tbtn" data-t="t4">Show table</button></div><div class="tw" id="t4" hidden></div></figure>
</section>

<section id="adoption"><h1><span class="theme">Visualization Theme 3: Adoption</span>More businesses say they use AI each month</h1>
<figure><figcaption>Share of businesses that used AI in the prior two weeks</figcaption>
<div class="legend"><span><i class="line" style="background:var(--s14)"></i>Oregon</span><span><i class="line" style="background:var(--ink)"></i>United States</span><span><i style="background:#F4E7C8"></i>Oregon's margin of error</span></div>
<div class="chart" id="c6"></div>
<p class="cap">Census Bureau survey tracked by Goldman Sachs. It is published for states, not counties.</p>
<div class="ctrl"><button class="tbtn" data-t="t6">Show table</button></div><div class="tw" id="t6" hidden></div></figure>
</section>

<details class="more" id="more"><summary>More detail</summary>
<h3>How much is the county's mix, and how much is the county?</h3>
<p id="mixcall"></p>
<h3>Is the make-up of work changing faster here?</h3>
<p>The Yale Budget Lab measures how different today's mix of work is from the mix when ChatGPT arrived. Here the same index is computed for the mix of industries: the share of jobs that would have to change industry to restore the 2022 mix. Smaller places always show more movement, because one employer's decision moves the needle.</p>
<figure><figcaption>Share of jobs that would have to change industry to restore the 2022 mix</figcaption>
<div class="legend" id="lg5"></div><div class="chart" id="c5"></div>
<div class="ctrl"><button class="tbtn" data-t="t5">Show table</button></div><div class="tw" id="t5" hidden></div></figure>
<h3>Are the sectors that use AI most the ones shedding jobs?</h3>
<p id="sectxt"></p>
<figure><figcaption>AI adoption by sector and that sector's job growth, <span class="an"></span></figcaption>
<div class="chart" id="c7"></div>
<p class="cap">Each circle is a sector, sized by its jobs. Across: share of the sector's businesses nationally that report using AI. Up: job growth over the prior twelve months. Hover a circle or open the table.</p>
<div class="ctrl"><button class="tbtn" data-t="t7">Show table</button></div><div class="tw" id="t7" hidden></div></figure>
<h3>Why the projection is a straight line</h3>
<p id="headnote"></p>
</details>

<details class="more" id="method"><summary>What this mirror shows, and what it cannot</summary>
<p><strong>It shows jobs, not residents, by county.</strong> Every figure counts private-sector jobs located in a county, from the quarterly payroll records employers file with the state (Bureau of Labor Statistics, Quarterly Census of Employment and Wages). These records are published by county, not by city, so Portland is seen through Multnomah County. Government jobs are not yet included.</p>
<p><strong>It cannot show cause.</strong> AI-exposed jobs falling behind is what the three research teams look for, but the same pattern can come from interest rates, from employers unwinding pandemic-era hiring, from head offices moving, or from local conditions. In most places shown here the gap was already open in 2023, within months of ChatGPT's release, so AI cannot be assumed to be the whole explanation. The page reports the pattern and leaves the cause open.</p>
<p><strong>AI can add jobs as well as remove them.</strong> Data centers are counted in the information sector, which scores as AI-exposed. In a county where data centers are being built and staffed, AI-exposed jobs can rise. Where only one or two employers operate in an industry, as with data centers in Crook County, their job counts are withheld from public records and do not appear here at all.</p>
<p><strong>Solid, dashed, shaded.</strong> Solid lines are measured and end in <span class="ql"></span>, because county records arrive about five months late. Dashed lines are a current estimate through <span class="cl"></span>: the monthly payroll survey for each sector, for the Portland metro or for Oregon, is applied to the county's mix of industries and adjusted by how far that calculation has missed in the past. The shaded range is a projection of the last three years' trend, 24 months ahead.</p>
<p><strong>The width of the shaded range is earned.</strong> Each month the method is re-tested against every past month for which the answer is now known, and the range is set by the size of those misses. A small county, or a method that tests poorly, gets a wide range. <span id="tunetxt"></span></p>
<p><strong>Ages 22 to 24.</strong> The Stanford study finds the clearest effects among the youngest workers. That view uses the Census Bureau's Quarterly Workforce Indicators, which report jobs by age and industry for each county. It is measured only, runs through <span class="aq"></span>, and uses broader industry groups. In small counties it rests on a few dozen or a few hundred jobs.</p>
<p><strong>How exposure is scored.</strong> Occupation scores come from Eloundou, Manning, Mishkin and Rock, "GPTs are GPTs" (<a href="https://www.science.org/doi/10.1126/science.adj0998" target="_blank" rel="noopener">Science, 2024</a>), the measure used in the Stanford study and one of those used by Yale. Each industry's score is the average for the people who work in it, from the Census Bureau's Current Population Survey. Industries are ranked, and the most-exposed fifth by national jobs, such as software and computer services, accounting, insurance, banking, legal services and corporate head offices, is the group called AI-exposed on this page.</p>
<h3>The three published methods</h3>
<div class="tw"><table class="wide"><thead><tr><th>Source</th><th>What it does nationally</th><th>How it is applied here</th></tr></thead><tbody>
<tr><td><a href="https://digitaleconomy.stanford.edu/publication/canaries-in-the-coal-mine/" target="_blank" rel="noopener">Stanford Digital Economy Lab</a>, "Canaries in the Coal Mine?"</td><td class="l">Compares employment in the most and least AI-exposed occupations, by age, using private payroll records.</td><td class="l">The same comparison for industries in each county, for all ages and for ages 22 to 24. Themes 1 and 2.</td></tr>
<tr><td><a href="https://budgetlab.yale.edu/topic/artificial-intelligence" target="_blank" rel="noopener">Yale Budget Lab</a>, "Tracking the Impact of AI on the Labor Market"</td><td class="l">Measures how fast the national mix of occupations is changing.</td><td class="l">The same index for each county's mix of industries. More Detail.</td></tr>
<tr><td><a href="https://www.gspublishing.com/content/research/en/reports/2026/09/01/d55f74c5-6e25-4bc3-98e4-dac4da447611.html" target="_blank" rel="noopener">Goldman Sachs</a>, "AI Adoption Tracker"</td><td class="l">Tracks the share of businesses using AI and relates adoption by sector to labor market outcomes.</td><td class="l">The same Census survey for Oregon, and the same sector comparison for each county. Theme 3 and More Detail.</td></tr>
</tbody></table></div>
<p class="note">None of these organizations has studied these counties, reviewed this page, or endorsed it. The figures here are this project's application of their published methods to public records.</p>
<p class="note">Sources: Bureau of Labor Statistics, Quarterly Census of Employment and Wages, private ownership, through <span class="ql"></span>, and Current Employment Statistics through <span class="cl"></span> (latest months preliminary). Census Bureau, Quarterly Workforce Indicators through <span class="aq"></span>; Business Trends and Outlook Survey through <span class="bl"></span>; Current Population Survey. Page data compiled <span class="gen"></span>.</p>
</details>

<section id="about"><h2>About this jobs data visualization</h2>
<p>Envision Portland Trends began in the summer of 2020 as a project to visualize the city's own housing data. The name centers one idea: whatever the subject, housing or employment, it is only being visualized and continually updated, so that the electorate or the elected can ponder what they see in the mirror. It is not a study. Where the page estimates or projects, it says so and shows how wide the uncertainty is.</p></section>

<footer><p>&copy; 2026 Conrad / Old i, LLC. Licensed under <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/" target="_blank" rel="license noopener">CC BY-NC-ND 4.0</a>. Measured data through <span class="ql"></span>; current estimate through <span class="cl"></span>.</p>
<p>The underlying employment and survey records are public records of the U.S. Bureau of Labor Statistics and the U.S. Census Bureau. The public sources are believed to be reliable, but are provided without warranty. Note, that corrections are welcomed. The compiled and classified data series, the current estimates and projections, along with the visualizations are the proprietary work of Conrad / Old i, LLC.</p>
<p>Figures and charts may be quoted or reproduced, unchanged and for non-commercial purposes, with acknowledgement: &ldquo;Source: envisionpdxtrends.com / Old i, LLC&rdquo; and we hope this work is helpful. Commercial use, adaptations, or republishing the data series in bulk requires written permission.</p>
<p><strong>Cite as:</strong> Johnson, N. A., et al. (2026). <em>Envision Portland Trends: How the nature of employment is shifting in Portland-area and Oregon counties</em>. Conrad / Old i, LLC. https://envisionpdxtrends.com</p></footer>
</main>
<script>
const D=__DATA__;
const CT=D.meta.counties, SHORT={}, IN={};
Object.keys(D.areas).forEach(k=>{const n=D.areas[k].name;SHORT[k]=n;IN[k]=k==='US'?'the United States':n});
const LBL=k=>D.areas[k].name.replace(' County','');
let A='MULT', AGE='all', VIEW='flat', CMP=false;
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], MONL=['January','February','March','April','May','June','July','August','September','October','November','December'];
const mi=d=>(+d.slice(0,4))*12+(+d.slice(5,7))-1, ml=d=>MON[+d.slice(5,7)-1]+' '+d.slice(0,4), mll=d=>MONL[+d.slice(5,7)-1]+' '+d.slice(0,4);
const qi=q=>(+q.slice(0,4))*12+(+q.slice(6))*3-1, ql=q=>'Q'+q.slice(6)+' '+q.slice(0,4), qll=q=>['first','second','third','fourth'][+q.slice(6)-1]+' quarter of '+q.slice(0,4);
const fx=(v,n=1)=>v==null?'':(+v).toFixed(n), sg=(v,n=1)=>v==null?'':(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(n);
const QL=D.meta.qlast, CL=D.meta.ceslast, QI=mi(QL);
const at=(arr,d)=>{const p=arr.find(p=>p.d===d);return p?p.v:null};
const avg=a=>a.reduce((s,v)=>s+v,0)/a.length;
function svg(w,h){return {w,h,s:[`<svg viewBox="0 0 ${w} ${h}" role="img">`],add(x){this.s.push(x)},end(){return this.s.join('')+'</svg>'}}}
function nice(lo,hi,n=5){const r=hi-lo||1,st0=Math.pow(10,Math.floor(Math.log10(r/n)));let st=st0;for(const m of [1,2,2.5,5,10]){if(r/(st0*m)<=n){st=st0*m;break}}const a=Math.floor(lo/st)*st,b=Math.ceil(hi/st)*st,t=[];for(let v=a;v<=b+1e-9;v+=st)t.push(+v.toFixed(6));return t}
/* time line chart. series:[{name,color,pts:[{x,v}],dash,w,label}], band:{pts:[{x,lo,hi}]}, gap:{a:pts,b:pts} */
function lineChart(id,o){
  const W=1040,H=o.h||380,L=56,R=o.right||110,T=16,B=34,el=document.getElementById(id);
  let xs=[],ys=[];o.series.forEach(s=>s.pts.forEach(p=>{xs.push(p.x);ys.push(p.v)}));
  if(o.band)o.band.pts.forEach(p=>{xs.push(p.x);ys.push(p.lo,p.hi)});
  const x0=Math.min(...xs),x1=Math.max(...xs);let lo=Math.min(...ys),hi=Math.max(...ys);if(o.zero){lo=Math.min(lo,0);hi=Math.max(hi,0)}if(o.ref!=null){lo=Math.min(lo,o.ref);hi=Math.max(hi,o.ref)}
  const pad=(hi-lo)*0.08;const tk=nice(o.floor0?0:lo-pad,hi+pad,6);lo=tk[0];hi=tk[tk.length-1];
  const X=x=>L+(x-x0)/(x1-x0)*(W-L-R),Y=v=>T+(hi-v)/(hi-lo)*(H-T-B);
  const g=svg(W,H);
  tk.forEach(v=>g.add(`<line class="grid" x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}"/><text class="ax" x="${L-8}" y="${Y(v)+4}" text-anchor="end">${o.yf?o.yf(v):v}</text>`));
  if(o.zero)g.add(`<line x1="${L}" x2="${W-R}" y1="${Y(0)}" y2="${Y(0)}" stroke="#111" stroke-width="1"/>`);
  if(o.ref!=null)g.add(`<line x1="${L}" x2="${W-R}" y1="${Y(o.ref)}" y2="${Y(o.ref)}" stroke="#111" stroke-width="1"/>`);
  if(x1-x0<=30){for(let m=Math.ceil(x0);m<=x1;m++)if(m%2===0)g.add(`<line class="grid" x1="${X(m)}" x2="${X(m)}" y1="${T}" y2="${H-B}"/><text class="ax" x="${X(m)}" y="${H-B+16}" text-anchor="middle">${MON[m%12]} ${Math.floor(m/12)}</text>`)}
  else for(let m=Math.ceil(x0/12)*12;m<=x1;m+=12)g.add(`<line class="grid" x1="${X(m)}" x2="${X(m)}" y1="${T}" y2="${H-B}"/><text class="ax" x="${X(m)}" y="${H-B+16}" text-anchor="middle">${m/12}</text>`);
  if(o.vline!=null)g.add(`<line x1="${X(o.vline)}" x2="${X(o.vline)}" y1="${T}" y2="${H-B}" stroke="var(--ink2)" stroke-dasharray="2 3"/><text class="bandl" x="${X(o.vline)+5}" y="${T+11}">${o.vlabel||''}</text>`);
  if(o.gap){const a=o.gap.a,b=o.gap.b;g.add(`<path d="M${a.map(q=>X(q.x)+','+Y(q.v)).join('L')}L${b.slice().reverse().map(q=>X(q.x)+','+Y(q.v)).join('L')}Z" fill="#E9DDF3" opacity=".75"/>`)}
  if(o.band){const p=o.band.pts;g.add(`<path d="M${p.map(q=>X(q.x)+','+Y(q.hi)).join('L')}L${p.slice().reverse().map(q=>X(q.x)+','+Y(q.lo)).join('L')}Z" fill="${o.band.fill||'var(--band)'}" stroke="${o.band.stroke||'none'}" stroke-width=".7" opacity="${o.band.op||1}"/>`)}
  o.series.forEach(s=>{if(!s.pts.length)return;g.add(`<path d="M${s.pts.map(p=>X(p.x)+','+Y(p.v)).join('L')}" fill="none" stroke="${s.color}" stroke-width="${s.w||2.5}" ${s.dash?`stroke-dasharray="${s.dash}"`:''} stroke-linejoin="round" stroke-linecap="round"/>`)});
  let labs=o.series.filter(s=>s.label&&s.pts.length).map(s=>{const p=s.pts[s.pts.length-1];return {t:s.label,c:s.color,x:X(p.x),y:Y(p.v)}}).sort((a,b)=>a.y-b.y);
  for(let i=1;i<labs.length;i++)if(labs[i].y-labs[i-1].y<14)labs[i].y=labs[i-1].y+14;
  labs.forEach(l=>g.add(`<text class="lab" x="${l.x+7}" y="${l.y+4}" fill="${l.c}">${l.t}</text>`));
  g.add(`<line id="${id}h" x1="0" x2="0" y1="${T}" y2="${H-B}" stroke="#111" stroke-width="1" opacity="0"/>`);
  el.innerHTML=g.end()+'<div class="tip"></div>';
  const tip=el.querySelector('.tip'),sv=el.querySelector('svg'),hl=el.querySelector('#'+id+'h');
  sv.addEventListener('mousemove',e=>{const r=sv.getBoundingClientRect(),px=(e.clientX-r.left)/r.width*W;let m=Math.round(x0+(px-L)/(W-L-R)*(x1-x0));if(m<x0||m>x1){tip.style.display='none';hl.setAttribute('opacity',0);return}
    const rows=o.tip?o.tip(m):[];if(!rows||!rows.length){tip.style.display='none';hl.setAttribute('opacity',0);return}
    hl.setAttribute('x1',X(m));hl.setAttribute('x2',X(m));hl.setAttribute('opacity',.35);
    tip.innerHTML=`<b>${MON[m%12]} ${Math.floor(m/12)}</b><br>`+rows.join('<br>');tip.style.display='block';
    const tx=(X(m)/W)*r.width;tip.style.left=Math.min(tx+14,r.width-230)+'px';tip.style.top='20px'});
  sv.addEventListener('mouseleave',()=>{tip.style.display='none';hl.setAttribute('opacity',0)});
}
const P=(arr,from)=>arr.filter(p=>!from||mi(p.d)>=mi(from)).map(p=>({x:mi(p.d),v:p.v}));
const split=pts=>[pts.filter(p=>p.x<=QI),pts.filter(p=>p.x>=QI)];
function table(id,head,rows){document.getElementById(id).innerHTML='<table><thead><tr>'+head.map(h=>`<th>${h}</th>`).join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>`<td>${c}</td>`).join('')+'</tr>').join('')+'</tbody></table>'}
const word=r=>r<97?'have fallen behind':r>103?'have pulled ahead':'have kept pace';
const DOT=c=>`<span style="color:${c}">●</span>`;

function hero(){const a=D.areas[A];
  if(AGE==='young'){const g=(D.age[A]||{}).y;
    if(!g){$('#find').textContent='No age detail is published for '+SHORT[A];$('#c1').innerHTML='';$('#cap1').textContent='';$('#sub1').textContent='';$('#lg1').innerHTML='';$('#t1').innerHTML='';return}
    const H=g.q.map((q,i)=>({x:qi(q),v:g.H[i]})),R=g.q.map((q,i)=>({x:qi(q),v:g.R[i]})),rel=g.H[g.H.length-1]/g.R[g.R.length-1]*100,lastq=g.q[g.q.length-1];
    const ser=[{color:'var(--s574)',pts:R,w:3,label:'All other'},{color:'var(--s75)',pts:H,w:3.5,label:'AI-exposed'}];
    if(CMP&&A!=='OR'&&D.age.OR){const o=D.age.OR.y;ser.unshift({color:'var(--s14)',pts:o.q.map((q,i)=>({x:qi(q),v:o.H[i]})),w:1.5,label:'Oregon, AI-exposed'})}
    lineChart('c1',{h:440,ref:100,series:ser,gap:{a:H,b:R},right:130,tip:m=>{const i=g.q.findIndex(q=>Math.abs(qi(q)-m)<=1);return i<0?[]:[`${DOT('var(--s75)')} AI-exposed: ${fx(g.H[i],1)}`,`${DOT('var(--s574)')} All other: ${fx(g.R[i],1)}`,ql(g.q[i])+', measured']}});
    $('#find').textContent=`For workers aged 22 to 24, jobs in AI-exposed industries ${word(rel)} in ${IN[A]}`;
    $('#cap1').textContent=`Jobs held by workers aged 22 to 24 in ${IN[A]}: AI-exposed industries and all other industries (2022 = 100)`;
    $('#lg1').innerHTML=`<span><i class="line" style="background:var(--s75)"></i>Jobs in AI-exposed industries</span><span><i class="line" style="background:var(--s574)"></i>Jobs in all other industries</span><span><i class="gapsw"></i>The shift</span>`;
    $('#sub1').innerHTML=`Measured through the ${qll(lastq)}; no estimate or projection for this view. Four-quarter average.${g.nH<400?` This rests on about ${g.nH.toLocaleString()} jobs held by this age group in AI-exposed industries, so treat it with caution.`:''}`;
    table('t1',['Quarter','AI-exposed industries','All other industries'],g.q.map((q,i)=>[ql(q),fx(g.H[i],1),fx(g.R[i],1)]));return}
  const h=P(a.idxH),r=P(a.idxR),[hm,hn]=split(h),[rm,rn]=split(r),last=h[h.length-1],lastR=r[r.length-1];
  const pr=[{x:lastR.x,v:lastR.v}].concat(a.projR.map((v,i)=>({x:lastR.x+i+1,v}))),relNow=a.rel[a.rel.length-1].v;
  const K=(v,i)=>a.projR[i]*v/100, ph=[{x:last.x,v:last.v}].concat(a.proj.map((p,i)=>({x:mi(p.d),v:K(p.v,i)}))),bd=[{x:last.x,lo:last.v,hi:last.v}].concat(a.proj.map((p,i)=>({x:mi(p.d),lo:K(p.lo,i),hi:K(p.hi,i)})));
  const ser=[];
  if(CMP){if(A!=='US')ser.push({color:'#999',pts:P(D.areas.US.idxH).filter(p=>p.x<=QI),w:1.5,label:'US, AI-exposed'});if(A!=='OR')ser.push({color:'var(--s14)',pts:P(D.areas.OR.idxH).filter(p=>p.x<=QI),w:1.5,label:'Oregon, AI-exposed'})}
  ser.push({color:'var(--s574)',pts:pr,w:1.5,dash:'1 4',label:'All other'},{color:'var(--purple-deep)',pts:ph,w:2.2,label:'AI-exposed'},{color:'var(--s574)',pts:rm,w:3},{color:'var(--s574)',pts:rn,w:3,dash:'5 4'},{color:'var(--s75)',pts:hm,w:3.5},{color:'var(--s75)',pts:hn,w:3.5,dash:'5 4'});
  lineChart('c1',{h:440,ref:100,series:ser,gap:{a:h,b:r},band:{pts:bd,fill:'var(--band)',stroke:'var(--purple)'},right:130,vline:last.x,vlabel:'projection',
    tip:m=>{const x=a.idxH.find(p=>mi(p.d)===m);if(x){const y=a.idxR.find(p=>mi(p.d)===m);return [`${DOT('var(--s75)')} AI-exposed: ${fx(x.v,1)}`,`${DOT('var(--s574)')} All other: ${fx(y.v,1)}`,m>QI?'Current estimate':'Measured']}
      const i=m-last.x-1,p=a.proj[i];return p?[`${DOT('var(--purple-deep)')} AI-exposed: ${fx(K(p.v,i),1)} (range ${fx(K(p.lo,i),1)} to ${fx(K(p.hi,i),1)})`,`${DOT('var(--s574)')} All other: ${fx(a.projR[i],1)}`,'Projection']:[]}});
  $('#find').textContent=`Jobs in AI-exposed industries ${word(relNow)} in ${IN[A]}`;
  $('#cap1').textContent=`Private-sector jobs in ${IN[A]}: AI-exposed industries and all other industries (November 2022 = 100)`;
  $('#lg1').innerHTML=`<span><i class="line" style="background:var(--s75)"></i>Jobs in AI-exposed industries</span><span><i class="line" style="background:var(--s574)"></i>Jobs in all other industries</span><span><i class="gapsw"></i>The shift</span><span><i class="dash"></i>Current estimate</span><span><i class="bandsw"></i>Projection, range of likely outcomes</span>`;
  const top=a.inds.slice().sort((x,y)=>Math.abs(y.sh*y.chg)-Math.abs(x.sh*x.chg))[0],p24=a.proj[23];
  const rising=relNow>100,up=a.shape==='flattening',shape=a.shape==='no clear curve'?(rising?'The lead has been growing at a steady pace.':'The gap has been widening at a steady pace.'):rising?(up?'The lead has been growing faster over time.':'The lead has been growing more slowly than it did earlier.'):(up?'The gap has been widening more slowly than it did in 2023 and 2024.':'The gap has been widening faster over time.');
  const dc=/^51(8R|RR)$/.test(top.c)?', the category that includes data centers':'';
  $('#sub1').innerHTML=`Solid lines are measured through ${mll(QL)}; dashed lines are a current estimate through ${mll(CL)}. ${relNow<97||relNow>103?shape:''} The biggest single mover is ${top.n.toLowerCase()}${dc} (${sg(top.chg,0)}%). ${a.coverage<95?`Public records cover about ${fx(a.coverage,0)}% of this county's private jobs; the rest are withheld to protect individual employers.`:''} ${a.now_rmse>2.5?'This county is small enough that the estimate and projection are rough, which is why the shaded range is wide.':''}`;
  const rows=a.idxH.filter(p=>(+p.d.slice(5,7))%6===0||p.d===CL||p.d==='2022-11').map(p=>[ml(p.d),mi(p.d)>QI?'Current estimate':'Measured',fx(p.v,1),fx(at(a.idxR,p.d),1),'']);
  a.proj.forEach((p,i)=>{if((i+1)%6===0)rows.push([ml(p.d),'Projection',fx(K(p.v,i),1),fx(a.projR[i],1),fx(K(p.lo,i),1)+' to '+fx(K(p.hi,i),1)])});
  table('t1',['Month','Kind','AI-exposed industries','All other industries','Range for AI-exposed'],rows)}

let plotlyP=null;
function loadPlotly(){if(window.Plotly)return Promise.resolve();if(!plotlyP)plotlyP=new Promise((ok,no)=>{const s=document.createElement('script');s.src='https://cdn.plot.ly/plotly-2.35.2.min.js';s.onload=ok;s.onerror=no;document.head.appendChild(s)});return plotlyP}
function d3(){const el=$('#c3d');$('#cap3d').textContent=AGE==='young'?'Jobs held by workers aged 22 to 24 in AI-exposed industries, relative to their jobs in all other industries, by county':'Jobs in AI-exposed industries relative to all other jobs, by county';
  if(!window.Plotly)el.innerHTML='<p class="msg">Loading the 3D view…</p>';
  loadPlotly().then(()=>{if(el.querySelector('.msg'))el.innerHTML='';const tr=[],order=CT.slice().reverse(),cs=[[0,'#500082'],[0.5,'#DCD3E6'],[1,'#00909A']];let xmin=null,xmax=null,zlo=100,zhi=100;
    order.forEach((k,i)=>{let xs,zs,cut;
      if(AGE==='young'){const g=(D.age[k]||{}).y;if(!g)return;xs=g.q.map(q=>{const m=qi(q);return `${Math.floor(m/12)}-${String(m%12+1).padStart(2,'0')}-01`});zs=g.H.map((v,j)=>v/g.R[j]*100);cut=xs.length}
      else{const r=D.areas[k].rel.filter(p=>mi(p.d)>=mi('2022-11'));xs=r.map(p=>p.d+'-01');zs=r.map(p=>p.v);cut=r.filter(p=>mi(p.d)<=QI).length}
      zlo=Math.min(zlo,...zs);zhi=Math.max(zhi,...zs);xmin=xs[0];xmax=xs[xs.length-1];
      const mk=(a,b,op)=>({type:'surface',x:xs.slice(a,b),y:[i-0.36,i+0.36],z:[zs.slice(a,b),zs.slice(a,b)],surfacecolor:[zs.slice(a,b),zs.slice(a,b)],cmin:80,cmax:120,colorscale:cs,showscale:false,opacity:op,name:LBL(k),hovertemplate:`<b>${LBL(k)}</b><br>%{x|%b %Y}<br>Index %{z:.1f}${op<1?' (current estimate)':''}<extra></extra>`,contours:{x:{highlight:false},y:{highlight:false},z:{highlight:false}}});
      tr.push(mk(0,cut,1));if(cut<xs.length)tr.push(mk(cut-1,xs.length,0.55));
      tr.push({type:'scatter3d',mode:'lines',x:xs,y:xs.map(()=>i),z:zs,line:{color:k===A?'#111':'#555',width:k===A?6:2},hoverinfo:'skip',showlegend:false})});
    tr.push({type:'surface',x:[xmin,xmax],y:[-0.6,order.length-0.4],z:[[100,100],[100,100]],colorscale:[[0,'#111'],[1,'#111']],showscale:false,opacity:0.08,hoverinfo:'skip'});
    Plotly.react(el,tr,{height:600,margin:{l:0,r:0,t:0,b:0},showlegend:false,font:{family:'Libre Franklin, Helvetica, Arial, sans-serif',size:12,color:'#111'},
      scene:{xaxis:{title:'',type:'date',gridcolor:'#E4E0E8',backgroundcolor:'#fff'},yaxis:{title:'',tickvals:order.map((k,i)=>i),ticktext:order.map(LBL),gridcolor:'#E4E0E8'},zaxis:{title:'',range:[Math.floor(zlo/5)*5-2,Math.ceil(zhi/5)*5+2],gridcolor:'#E4E0E8'},aspectmode:'manual',aspectratio:{x:1.6,y:1.5,z:0.7},camera:{eye:{x:-1.75,y:-2.0,z:1.0},center:{x:0.05,y:0,z:-0.22}}}},{displayModeBar:false,responsive:true})
  }).catch(()=>{el.innerHTML='<p class="msg">The 3D view could not load. Choose "One county" to see the same data as a flat chart.</p>'})}

function c4(){const a=D.areas[A],rows=a.inds,W=1040,rh=44,L=380,R=40,T=26,H=T+rows.length*rh+8;
  const vs=rows.flatMap(r=>[r.chg,r.us]).filter(v=>v!=null),lo=Math.max(-100,Math.min(-5,...vs)),hi=Math.min(120,Math.max(5,...vs)),tk=nice(lo,hi,6),a0=tk[0],a1=tk[tk.length-1],X=v=>L+(Math.max(a0,Math.min(a1,v))-a0)/(a1-a0)*(W-L-R);
  const g=svg(W,H);tk.forEach(v=>g.add(`<line class="grid" x1="${X(v)}" x2="${X(v)}" y1="${T-6}" y2="${H-6}"/><text class="ax" x="${X(v)}" y="14" text-anchor="middle">${sg(v,0)}%</text>`));
  g.add(`<line x1="${X(0)}" x2="${X(0)}" y1="${T-6}" y2="${H-6}" stroke="#111"/>`);
  rows.forEach((r,i)=>{const y=T+i*rh;const nm=r.n.length>52?r.n.slice(0,50)+'…':r.n;
    g.add(`<g class="barrow"><text x="${L-10}" y="${y+20}" text-anchor="end" style="font-weight:600">${nm}</text>`);
    g.add(`<rect x="${Math.min(X(0),X(r.chg))}" y="${y+4}" width="${Math.abs(X(r.chg)-X(0))}" height="15" fill="var(--s75)"><title>${r.n}: ${sg(r.chg,1)}% (${fx(r.sh,1)}% of local jobs in Nov 2022)</title></rect>`);
    if(A!=='US'&&r.us!=null)g.add(`<rect x="${Math.min(X(0),X(r.us))}" y="${y+21}" width="${Math.abs(X(r.us)-X(0))}" height="11" fill="#999"><title>United States: ${sg(r.us,1)}%</title></rect>`);
    g.add('</g>')});
  $('#c4').innerHTML=g.end();
  table('t4',['Industry','Share of local jobs, Nov 2022',SHORT[A]+', change since Nov 2022','United States, change since Nov 2022'],rows.map(r=>[r.n,fx(r.sh,1)+'%',sg(r.chg,1)+'%',r.us==null?'':sg(r.us,1)+'%']))}
function c5(){const ks=[...new Set([A,'OR','US'])],col=k=>k===A?'var(--purple)':k==='OR'?'var(--s14)':'#111';
  lineChart('c5',{floor0:true,h:320,series:ks.map(k=>({color:col(k),pts:P(D.areas[k].dis),w:k===A?3.5:2,label:LBL(k)})),yf:v=>v+'%',tip:m=>ks.map(k=>{const p=D.areas[k].dis.find(p=>mi(p.d)===m);return p?`${DOT(col(k))} ${LBL(k)}: ${fx(p.v,1)}%`:''}).filter(Boolean)});
  $('#lg5').innerHTML=ks.map(k=>`<span><i class="line" style="background:${col(k)}"></i>${SHORT[k]}</span>`).join('');
  const ds=D.areas.US.dis.filter(p=>(+p.d.slice(5,7))%6===0).map(p=>p.d);table('t5',['Month'].concat(ks.map(k=>SHORT[k])),ds.map(d=>[ml(d)].concat(ks.map(k=>fx(at(D.areas[k].dis,d),2)+'%'))))}
function c6(){const b=D.btos,dx=d=>mi(d)+((+d.slice(8,10))-1)/30,S=arr=>arr.map(p=>({x:dx(p.d),v:p.v}));
  const band=b.or_now.map(p=>({x:dx(p.d),lo:p.v-1.645*p.se,hi:p.v+1.645*p.se}));
  lineChart('c6',{h:340,series:[{color:'var(--ink)',pts:S(b.us_now),w:3,label:'United States'},{color:'var(--s14)',pts:S(b.or_now),w:3,label:'Oregon'}],band:{pts:band,fill:'#F4E7C8',op:.7},yf:v=>v+'%',
   tip:m=>{const f=arr=>arr.filter(p=>mi(p.d)===m).pop();const u=f(b.us_now),o=f(b.or_now);return u?[`${DOT('var(--s14)')} Oregon: ${fx(o.v,1)}% (±${fx(1.645*o.se,1)})`,`● United States: ${fx(u.v,1)}%`]:[]}});
  table('t6',['Survey period ending','Oregon, used AI','Oregon, margin of error','Oregon, expect to in six months','United States, used AI','United States, expect to in six months'],b.us_now.filter((p,i)=>i%2===0||i===b.us_now.length-1).map(p=>{const o=b.or_now.find(q=>q.d===p.d)||{},on=b.or_next.find(q=>q.d===p.d)||{},un=b.us_next.find(q=>q.d===p.d)||{};return [p.d,fx(o.v,1)+'%','±'+fx(1.645*o.se,1),fx(on.v,1)+'%',fx(p.v,1)+'%',fx(un.v,1)+'%']}))}
function c7(){const b=D.btos,all=b.sectors.filter(s=>s[A]!=null&&s[A+'_w']>0),tw=all.reduce((s,p)=>s+p[A+'_w'],0),pts=all.filter(p=>p[A+'_w']/tw>=0.008),W=1040,H=400,L=56,R=30,T=16,B=44;
  if(!pts.length){$('#c7').innerHTML='';$('#sectxt').textContent='';return}
  const xs=pts.map(p=>p.adopt),ys=pts.map(p=>p[A]),tx=nice(Math.min(...xs)-2,Math.max(...xs)+2,6),ty=nice(Math.min(...ys,-1)-.5,Math.max(...ys,1)+.5,6);
  const X=v=>L+(v-tx[0])/(tx[tx.length-1]-tx[0])*(W-L-R),Y=v=>T+(ty[ty.length-1]-v)/(ty[ty.length-1]-ty[0])*(H-T-B),wm=Math.max(...pts.map(p=>p[A+'_w']));
  const g=svg(W,H);ty.forEach(v=>g.add(`<line class="grid" x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}"/><text class="ax" x="${L-8}" y="${Y(v)+4}" text-anchor="end">${sg(v,0)}%</text>`));
  tx.forEach(v=>g.add(`<text class="ax" x="${X(v)}" y="${H-B+16}" text-anchor="middle">${v}%</text>`));
  g.add(`<line x1="${L}" x2="${W-R}" y1="${Y(0)}" y2="${Y(0)}" stroke="#111"/><text class="ax" x="${(L+W-R)/2}" y="${H-6}" text-anchor="middle">Share of the sector's businesses using AI (national)</text>`);
  pts.slice().sort((a,b)=>b[A+'_w']-a[A+'_w']).forEach(p=>{const r=6+22*Math.sqrt(p[A+'_w']/wm);g.add(`<circle cx="${X(p.adopt)}" cy="${Y(p[A])}" r="${r}" fill="var(--s75)" fill-opacity=".28" stroke="var(--s75)" stroke-width="1.5"><title>${p.n}: ${fx(p.adopt,1)}% use AI; jobs ${sg(p[A],1)}%</title></circle>`)});
  const short=n=>n.replace('Professional, scientific and technical services','Professional and technical').replace(' and social assistance','').replace(', rental and leasing','').replace(' (private)','').replace('Administrative and support services','Administrative support').replace('Arts, entertainment and recreation','Arts and recreation').replace('Accommodation and food services','Food and lodging').replace('Transportation and warehousing','Transportation');
  const placed=[];pts.slice().sort((a,b)=>b[A+'_w']-a[A+'_w']).forEach(p=>{const r=6+22*Math.sqrt(p[A+'_w']/wm),t=short(p.n),w=t.length*6.4;
    for(const y of [Y(p[A])-r-5,Y(p[A])+r+13]){const bx={x0:X(p.adopt)-w/2,x1:X(p.adopt)+w/2,y0:y-11,y1:y+3};
      if(bx.x0<L||bx.x1>W-4||bx.y0<T-4||bx.y1>H-B)continue;
      if(placed.some(q=>bx.x0<q.x1&&bx.x1>q.x0&&bx.y0<q.y1&&bx.y1>q.y0))continue;
      placed.push(bx);g.add(`<text class="ax" x="${X(p.adopt)}" y="${y}" text-anchor="middle" style="fill:var(--ink)">${t}</text>`);break}});
  $('#c7').innerHTML=g.end();
  table('t7',['Sector','Businesses using AI (national)','Job growth, '+SHORT[A]],all.slice().sort((a,b)=>b.adopt-a.adopt).map(p=>[p.n,fx(p.adopt,1)+'%',sg(p[A],1)+'%']));
  const c=b.corr[A],str=Math.abs(c.r)<.2?'almost no relationship':Math.abs(c.r)<.45?'a weak relationship':'a clear relationship';
  $('#sectxt').innerHTML=`Goldman Sachs compares each sector's AI adoption with its labor market. Doing the same for ${IN[A]} shows ${str} so far: weighted by jobs, the correlation between a sector's adoption rate and its job growth is ${sg(c.r,2)} (0 is none, −1 is a perfect inverse).`}
function texts(){const a=D.areas[A];$$('.an').forEach(e=>e.textContent=SHORT[A]);$$('.ql').forEach(e=>e.textContent=mll(QL));$$('.cl').forEach(e=>e.textContent=mll(CL));$$('.bl').forEach(e=>e.textContent=D.btos.latest);$$('.gen').forEach(e=>e.textContent=D.meta.generated);
  const aq=(D.age.OR||D.age.MULT||{}).y;$$('.aq').forEach(e=>e.textContent=aq?'the '+qll(aq.q[aq.q.length-1]):'');
  const gp=avg(a.gap.filter(p=>mi(p.d)<=QI).slice(-6).map(p=>p.v)),im=a.implied.length?avg(a.implied.slice(-6).map(p=>p.v)):null;
  $('#mixcall').innerHTML=A==='US'||im==null?`Across the United States, jobs in AI-exposed industries have grown ${fx(Math.abs(gp),1)} percentage points a year ${gp<0?'slower':'faster'} than all other jobs over the six months to ${mll(QL)}.`:`If every industry in ${IN[A]} had simply grown at its national rate, AI-exposed jobs would be growing ${sg(im,1)} percentage points a year relative to all other jobs. The measured figure is ${sg(gp,1)}. The difference, ${sg(gp-im,1)} points, is local: AI-exposed industries are ${gp<im?'doing worse':'doing better'} here than the same industries nationally.`;
  const st=a.proj_model==='straight trend',bt=a.bt[st?'1':'2'],bq=a.bt[st?'2':'1'];
  $('#headnote').innerHTML=`Slow changes can compound, so a straight trend and a curved trend are both tested against the past every month. Starting from each month since late 2022, each projects ahead using only what was known then. For ${IN[A]}, one year out the ${st?'straight':'curved'} trend typically missed by ${fx(bt['12'][0],1)}% and the ${st?'curved':'straight'} trend by ${fx(bq['12'][0],1)}%; two years out, by ${fx(bt['24'][0],1)}% and ${fx(bq['24'][0],1)}%. The one that tests better sets the projection and the shaded range, so the ${st?'straight':'curved'} trend is used here. If the other starts testing better, it takes over.`;
  $('#tunetxt').innerHTML=`For ${IN[A]}, the current estimate has typically missed the measured growth gap by about ${fx(a.now_rmse,1)} percentage points across ${a.now_n} past trials. That record is rebuilt from published history, which includes later revisions, so it is somewhat kinder than a live record would be. Each month's estimates are saved so that a live record accumulates.`}
function draw(){const flat=VIEW==='flat';$('#flatfig').hidden=!flat;$('#d3fig').hidden=flat;$('#cmpw').style.display=flat?'':'none';
  texts();hero();if(!flat)d3();c4();c5();c6();c7()}
$('#geo').innerHTML=D.meta.groups.concat([['Reference',['OR','US']]]).map(g=>`<div class="row"><b>${g[0]}</b><span class="seg" role="group" aria-label="${g[0]}">${g[1].map(k=>`<button data-a="${k}" aria-pressed="${k===A}">${LBL(k)}</button>`).join('')}</span></div>`).join('');
$('#geo').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;A=b.dataset.a;$$('#geo button').forEach(x=>x.setAttribute('aria-pressed',x===b));draw()});
[['#age',v=>AGE=v],['#view',v=>VIEW=v]].forEach(([id,set])=>$(id).addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;set(b.dataset.v);$$(id+' button').forEach(x=>x.setAttribute('aria-pressed',x===b));draw()}));
$('#cmp').addEventListener('change',e=>{CMP=e.target.checked;draw()});
document.addEventListener('click',e=>{const b=e.target.closest('.tbtn');if(!b)return;const t=document.getElementById(b.dataset.t);t.hidden=!t.hidden;b.textContent=t.hidden?'Show table':'Hide table'});
if(location.hash==='#method'||location.hash==='#more'){const d=document.querySelector(location.hash);if(d)d.open=true}
$$('nav a').forEach(a=>a.addEventListener('click',()=>{const d=document.querySelector(a.getAttribute('href'));if(d&&d.tagName==='DETAILS')d.open=true}));
draw();
</script></body></html>"""

html = HTML.replace('__CSS__', CSS + EXTRA_CSS).replace('__DATA__', json.dumps(D, separators=(',', ':'))).replace('__HOUSING__', housing_url)
os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
open(out_path, 'w').write(html)
print('wrote', out_path, len(html))

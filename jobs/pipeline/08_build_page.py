"""Builds jobs.html (Job Trends) for envisionpdxtrends.com from jobs_data.json.
All of the page's wording lives here. Styling is taken from the housing page so the two match."""
import json, sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
data_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'data', 'jobs_data.json')
css_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'site_css.txt')
out_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', 'out', 'jobs.html')
housing_url = sys.argv[4] if len(sys.argv) > 4 else 'https://envisionpdxtrends.com/'
D = json.load(open(data_path))
CSS = open(css_path).read()

EXTRA_CSS = """
.forces{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;width:100%;padding-bottom:8px;border-bottom:1px solid var(--rule);margin-bottom:4px}
.forces .lbl{font:700 20px/1.1 var(--display);color:var(--purple)}
.forces .seg a{font:600 14px var(--body);padding:7px 14px;text-decoration:none;color:var(--purple);background:#fff;display:block}
.forces .seg a[aria-current=page]{background:var(--purple);color:#fff}
.geo{position:sticky;top:0;background:var(--wash);border-left:6px solid var(--purple);padding:12px 18px;margin:22px 0 6px;display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center}
.geo b{font-weight:600}
.kind{display:inline-block;font:600 11px var(--body);letter-spacing:.06em;text-transform:uppercase;padding:2px 7px;border-radius:3px;margin-right:6px;vertical-align:1px}
.kind.m{background:var(--ink);color:#fff}.kind.n{background:var(--gold);color:#111}.kind.p{background:var(--band);color:var(--purple-deep);border:1px solid var(--purple)}
.legend i.dash{background:none;border-top:3px dashed var(--ink);height:0;width:18px;vertical-align:3px}
.legend i.dot{background:none;border-top:3px dotted var(--ink2);height:0;width:18px;vertical-align:3px}
.legend i.line{height:3px;width:18px;vertical-align:3px;border-radius:0}
.legend i.bandsw{background:var(--band);border:1px solid var(--purple)}
.tile b small{font:600 16px var(--body);color:var(--ink2)}
.barrow text{font:12px var(--body);fill:var(--ink)}
table.wide th:nth-child(3){text-align:left}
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
<nav aria-label="Sections"><a href="#mix">Exposure</a><a href="#flow">Flow</a><a href="#heading">Heading</a><a href="#kinds">Kinds of Work</a><a href="#churn">Mix Shift</a><a href="#adoption">Adoption</a><a href="#method">Method</a><a href="#about">About</a></nav>
</div></header>
<main id="top">
<div class="hero"><div class="eyebrow">How the nature of employment is shifting in Portland, Oregon &middot; 2022 to 2028</div>
<p class="welcome">The jobs side reflects Portland through the lens of the published methods being developed by Stanford, Yale, and Goldman Sachs. Those teams study how artificial intelligence is changing work across the United States. This page applies their published approaches to public records of the jobs located in the City of Portland, the Portland metro area and Oregon, and updates each month. It is a mirror, not a verdict: it shows which kinds of work are growing and which are tapering, so that the electorate and the elected can ponder what they see, and decide if they like it or want to opt for change.</p>
<h1><span class="theme">Visualization Theme 1: Exposure</span>How much of Portland's work sits in the path of AI</h1>
<p class="lede">Employment is a flow; thus, shares and rates are the measures.</p>
<div class="geo"><b>Show:</b><span class="seg" id="geo" role="group" aria-label="Geography"></span><span class="note" id="geonote" style="margin:0"></span></div>
<div class="tiles" id="tiles"></div>
<p class="note"><span class="kind m">Measured</span>counted from employer payroll records. <span class="kind n">Current estimate</span>the months since the last count, estimated from newer monthly data. <span class="kind p">Projection</span>where the recent trend points, drawn as a range.</p>
</div>

<section id="mix"><h2 class="sub2">The share of jobs in the most AI-exposed industries</h2>
<p>Researchers at Stanford and Yale score each occupation by how much of its work today's AI systems can do. Here those scores are rolled up to industries, and industries are ranked. The most-exposed fifth of industries nationally, such as software and computer services, accounting, insurance, banking, legal services and corporate head offices, is the group tracked on this page. <span id="mixtxt"></span></p>
<figure><figcaption>Share of private-sector jobs in the most AI-exposed fifth of industries</figcaption>
<div class="sub">Twelve-month average. Solid: measured. Dashed: current estimate.</div>
<div class="ctrl"><button class="tbtn" data-t="t1">Show table</button></div>
<div class="legend" id="lg1"></div><div class="chart" id="c1"></div><div class="tw" id="t1" hidden></div></figure>
</section>

<section id="flow"><h1><span class="theme">Visualization Theme 2: Flow</span>Which jobs are growing and which are tapering</h1>
<p class="lede">The same economy can be adding one kind of work while shedding another.</p>
<p id="flowtxt"></p>
<figure><figcaption>Job growth over the prior twelve months: most AI-exposed industries and all other industries, <span class="an"></span></figcaption>
<div class="sub">Percent change from the same month a year earlier. Solid: measured. Dashed: current estimate. Payroll records are reclassified each January, when employers can be reassigned to a different industry or county; a step that lasts exactly twelve months, as in 2024 for Multnomah County, may partly reflect that and not jobs lost.</div>
<div class="ctrl"><button class="tbtn" data-t="t2">Show table</button></div>
<div class="legend"><span><i class="line" style="background:var(--s75)"></i>Most AI-exposed fifth of industries</span><span><i class="line" style="background:var(--s574)"></i>All other industries</span></div>
<div class="chart" id="c2"></div><div class="tw" id="t2" hidden></div></figure>
<div class="call"><p id="mixcall"></p></div>
</section>

<section id="heading"><h1><span class="theme">Visualization Theme 3: Heading</span>Where the trend points over the next two years</h1>
<p class="lede">Slow changes compound. The shape of the line matters as much as its slope.</p>
<p id="headtxt"></p>
<figure><figcaption>Jobs in the most AI-exposed industries relative to all other jobs, <span class="an"></span> (November 2022 = 100)</figcaption>
<div class="sub">A reading of 90 means these jobs have shrunk 10% relative to all other private-sector jobs since November 2022. The shaded range is where 8 in 10 outcomes would be expected to fall, based on how far this method has missed when tested against the past. A wide range means the method has not earned confidence.</div>
<div class="ctrl"><button class="tbtn" data-t="t3">Show table</button></div>
<div class="legend"><span><i class="line" style="background:var(--s75)"></i>Measured</span><span><i class="dash" style="border-color:var(--s75)"></i>Current estimate</span><span><i class="line" style="background:var(--purple-deep)"></i>Projection, straight trend</span><span><i class="bandsw"></i>Range of likely outcomes</span><span><i class="dot"></i>Projection if the recent curve continued</span><span id="lg3us"><i class="line" style="background:#999"></i>United States, measured</span></div>
<div class="chart" id="c3"></div><div class="tw" id="t3" hidden></div></figure>
<p class="note" id="headnote"></p>
</section>

<section id="kinds"><h1><span class="theme">Visualization Theme 4: Kinds of Work</span>Which AI-exposed industries are changing most</h1>
<p class="lede">The twelve largest AI-exposed industries, and how each has changed since November 2022.</p>
<figure><figcaption>Change in jobs since November 2022, <span class="an"></span> compared with the same industry nationally</figcaption>
<div class="sub">Twelve-month average through <span class="ql"></span>, measured. Industries are ordered by their share of local jobs.</div>
<div class="ctrl"><button class="tbtn" data-t="t4">Show table</button></div>
<div class="legend"><span><i style="background:var(--s75)"></i><span class="an"></span></span><span><i style="background:#999"></i>United States</span></div>
<div class="chart" id="c4"></div><div class="tw" id="t4" hidden></div></figure>
</section>

<section id="churn"><h1><span class="theme">Visualization Theme 5: Mix Shift</span>Is the make-up of work changing faster here?</h1>
<p class="lede">The Yale Budget Lab asks a simple question: how different is today's mix of work from the mix when ChatGPT arrived?</p>
<p>Yale answers it for occupations nationally. Here the same index is computed for the mix of industries in each place. It is the share of jobs that would have to move to a different industry to recreate the mix of 2022, the year ChatGPT was released. <span id="churntxt"></span> Smaller places always show more movement than the nation, because a single employer's decision moves the needle.</p>
<figure><figcaption>Share of jobs that would have to change industry to restore the 2022 mix</figcaption>
<div class="sub">Dissimilarity index across about 300 industries, twelve-month average against the 2022 average, measured.</div>
<div class="ctrl"><button class="tbtn" data-t="t5">Show table</button></div>
<div class="legend" id="lg5"></div><div class="chart" id="c5"></div><div class="tw" id="t5" hidden></div></figure>
</section>

<section id="adoption"><h1><span class="theme">Visualization Theme 6: Adoption</span>How many businesses say they use AI</h1>
<p class="lede">Goldman Sachs tracks a Census Bureau survey that asks businesses every two weeks whether they used AI.</p>
<p id="adopttxt"></p>
<figure><figcaption>Share of businesses that used AI in the prior two weeks</figcaption>
<div class="sub">Census Bureau Business Trends and Outlook Survey. Solid: used AI. Dashed: expect to be using AI in six months. The shaded band is the survey's margin of error for Oregon. The survey does not publish a figure for the Portland metro or the city.</div>
<div class="ctrl"><button class="tbtn" data-t="t6">Show table</button></div>
<div class="legend"><span><i class="line" style="background:var(--s14)"></i>Oregon</span><span><i class="line" style="background:var(--ink)"></i>United States</span></div>
<div class="chart" id="c6"></div><div class="tw" id="t6" hidden></div></figure>
<h3>Are the sectors that use AI most the ones shedding jobs?</h3>
<p id="sectxt"></p>
<figure><figcaption>AI adoption by sector and that sector's job growth, <span class="an"></span></figcaption>
<div class="sub">Each circle is a sector, sized by its jobs. Hover a circle or open the table for every sector; the smallest sectors are in the table only. Across: share of the sector's businesses nationally that report using AI. Up: job growth over the prior twelve months, six-month average. <span id="secsrc"></span></div>
<div class="ctrl"><button class="tbtn" data-t="t7">Show table</button></div>
<div class="chart" id="c7"></div><div class="tw" id="t7" hidden></div></figure>
<p class="note" id="hcnote"></p>
</section>

<section id="method"><h2>What this mirror shows, and what it cannot</h2>
<p><strong>It shows jobs, not residents.</strong> Every figure counts private-sector jobs located in a place, from the quarterly payroll records employers file with the state (the Bureau of Labor Statistics Quarterly Census of Employment and Wages). Government jobs are not yet included.</p>
<p><strong>The city is seen through Multnomah County.</strong> Payroll records are published by county, not by city. Most of Multnomah County's jobs are in Portland. The metro area is the seven-county Portland-Vancouver-Hillsboro area, built here from its counties using only industries that are published for every month.</p>
<p><strong>It cannot show cause.</strong> A falling share of AI-exposed jobs is what the three research teams look for, but the same pattern can come from interest rates, from employers unwinding pandemic-era hiring, from head offices moving, or from conditions particular to downtown Portland. <span id="causetxt"></span></p>
<p><strong>Measured figures end in <span class="ql"></span>.</strong> County payroll records arrive about five months late. The months since then are a current estimate: monthly payroll survey results for each sector are applied to the local mix of industries, then adjusted by how far that same calculation has missed in the past.</p>
<p><strong>The projection is a trend, not a forecast of events.</strong> It extends the last three years of the relative index. Each month, the method is re-tested against every past month for which the answer is now known, and the range is set by the size of those misses. If the method tests poorly, the range widens. <span id="tunetxt"></span></p>
<p><strong>How exposure is scored.</strong> Occupation scores come from Eloundou, Manning, Mishkin and Rock, "GPTs are GPTs" (<a href="https://www.science.org/doi/10.1126/science.adj0998" target="_blank" rel="noopener">Science, 2024</a>), the measure used in the Stanford study and one of those used by Yale. Each industry's score is the average for the people who work in it, from the Census Bureau's Current Population Survey for August to October 2026. Industries are then ranked so that each fifth holds one-fifth of national jobs in the year ending November 2022.</p>
<h3>The three published methods</h3>
<div class="tw"><table class="wide"><thead><tr><th>Source</th><th>What it does nationally</th><th>How it is applied here</th></tr></thead><tbody>
<tr><td><a href="https://digitaleconomy.stanford.edu/publication/canaries-in-the-coal-mine/" target="_blank" rel="noopener">Stanford Digital Economy Lab</a>, "Canaries in the Coal Mine?"</td><td class="l">Compares employment in the most and least AI-exposed occupations, by age, using private payroll records.</td><td class="l">The same most-exposed versus the rest comparison, for industries and all ages, since age is not published for local jobs. Themes 1 to 4.</td></tr>
<tr><td><a href="https://budgetlab.yale.edu/topic/artificial-intelligence" target="_blank" rel="noopener">Yale Budget Lab</a>, "Tracking the Impact of AI on the Labor Market"</td><td class="l">Measures how fast the national mix of occupations is changing, and the share of workers by exposure.</td><td class="l">The same index and shares, for the local mix of industries. Themes 1 and 5.</td></tr>
<tr><td><a href="https://www.gspublishing.com/content/research/en/reports/2026/09/01/d55f74c5-6e25-4bc3-98e4-dac4da447611.html" target="_blank" rel="noopener">Goldman Sachs</a>, "AI Adoption Tracker"</td><td class="l">Tracks the share of businesses using AI and relates adoption by sector to labor market outcomes.</td><td class="l">The same Census survey for Oregon, and the same sector comparison for each place. Theme 6.</td></tr>
</tbody></table></div>
<p class="note">None of these organizations has studied Portland, reviewed this page, or endorsed it. The figures here are this project's application of their published methods to public records.</p>
<h3>Sources</h3>
<p class="note">Bureau of Labor Statistics, Quarterly Census of Employment and Wages, private ownership, four-digit industries, through <span class="ql"></span>. Bureau of Labor Statistics, Current Employment Statistics, national, Oregon and Portland-Vancouver-Hillsboro, not seasonally adjusted, through <span class="cl"></span> (latest months preliminary). Census Bureau, Business Trends and Outlook Survey, through <span class="bl"></span>. Census Bureau, Current Population Survey public-use files. Page data compiled <span class="gen"></span>.</p>
</section>

<section id="about"><h2>About this jobs data visualization</h2>
<p>Envision Portland Trends began in the summer of 2020 as a project to visualize the city's own housing data. The name centers one idea: whatever the subject, housing or employment, it is only being visualized and continually updated, so that the electorate or the elected can ponder what they see in the mirror. The jobs side reflects Portland through the lens of the published methods being developed by Stanford, Yale, and Goldman Sachs. It is not a study. Where the page estimates or projects, it says so and shows how wide the uncertainty is.</p></section>

<footer><p>&copy; 2026 Conrad / Old i, LLC. Licensed under <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/" target="_blank" rel="license noopener">CC BY-NC-ND 4.0</a>. Measured data through <span class="ql"></span>; current estimate through <span class="cl"></span>.</p>
<p>The underlying employment and survey records are public records of the U.S. Bureau of Labor Statistics and the U.S. Census Bureau. The public sources are believed to be reliable, but are provided without warranty. Note, that corrections are welcomed. The compiled and classified data series, the current estimates and projections, along with the visualizations are the proprietary work of Conrad / Old i, LLC.</p>
<p>Figures and charts may be quoted or reproduced, unchanged and for non-commercial purposes, with acknowledgement: &ldquo;Source: envisionpdxtrends.com / Old i, LLC&rdquo; and we hope this work is helpful. Commercial use, adaptations, or republishing the data series in bulk requires written permission.</p>
<p><strong>Cite as:</strong> Johnson, N. A., et al. (2026). <em>Envision Portland Trends: How the nature of employment is shifting in Portland, Oregon</em>. Conrad / Old i, LLC. https://envisionpdxtrends.com</p></footer>
</main>
<script>
const D=__DATA__;
const AR=['MULT','MSA','OR','US'], SHORT={MULT:'City of Portland',MSA:'Portland metro',OR:'Oregon',US:'United States'};
const COL={MULT:'#500082',MSA:'#00909A',OR:'#A86F00',US:'#111'}, IN={MULT:'the City of Portland',MSA:'the Portland metro',OR:'Oregon',US:'the United States'};
let A='MULT';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], MONL=['January','February','March','April','May','June','July','August','September','October','November','December'];
const mi=d=>(+d.slice(0,4))*12+(+d.slice(5,7))-1, ml=d=>MON[+d.slice(5,7)-1]+' '+d.slice(0,4), mll=d=>MONL[+d.slice(5,7)-1]+' '+d.slice(0,4);
const fx=(v,n=1)=>v==null?'':(+v).toFixed(n), sg=(v,n=1)=>v==null?'':(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(n);
const QL=D.meta.qlast, CL=D.meta.ceslast, QI=mi(QL);
const at=(arr,d)=>{const p=arr.find(p=>p.d===d);return p?p.v:null};
const avg=a=>a.reduce((s,v)=>s+v,0)/a.length;
function svg(w,h){return {w,h,s:[`<svg viewBox="0 0 ${w} ${h}" role="img">`],add(x){this.s.push(x)},end(){return this.s.join('')+'</svg>'}}}
function nice(lo,hi,n=5){const r=hi-lo||1,st0=Math.pow(10,Math.floor(Math.log10(r/n)));let st=st0;for(const m of [1,2,2.5,5,10]){if(r/(st0*m)<=n){st=st0*m;break}}const a=Math.floor(lo/st)*st,b=Math.ceil(hi/st)*st,t=[];for(let v=a;v<=b+1e-9;v+=st)t.push(+v.toFixed(6));return t}
/* generic time line chart. series:[{name,color,pts:[{x,v}],dash,w}], band:{pts:[{x,lo,hi}],fill}, x in month index */
function lineChart(id,o){
  const W=1040,H=o.h||380,L=56,R=o.right||110,T=16,B=34,el=document.getElementById(id);
  let xs=[],ys=[];o.series.forEach(s=>s.pts.forEach(p=>{xs.push(p.x);ys.push(p.v)}));
  if(o.band)o.band.pts.forEach(p=>{xs.push(p.x);ys.push(p.lo,p.hi)});
  const x0=Math.min(...xs),x1=Math.max(...xs);let lo=Math.min(...ys),hi=Math.max(...ys);if(o.zero){lo=Math.min(lo,0);hi=Math.max(hi,0)}
  const pad=(hi-lo)*0.06;const tk=nice(o.floor0?0:lo-pad,hi+pad,6);lo=tk[0];hi=tk[tk.length-1];
  const X=x=>L+(x-x0)/(x1-x0)*(W-L-R),Y=v=>T+(hi-v)/(hi-lo)*(H-T-B);
  const g=svg(W,H);
  if(o.shade)o.shade.forEach(z=>g.add(`<rect x="${X(Math.max(z.a,x0))}" y="${T}" width="${X(Math.min(z.b,x1))-X(Math.max(z.a,x0))}" height="${H-T-B}" fill="${z.fill}"/><text class="bandl" x="${X(Math.max(z.a,x0))+4}" y="${T+12}">${z.label}</text>`));
  tk.forEach(v=>g.add(`<line class="grid" x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}"/><text class="ax" x="${L-8}" y="${Y(v)+4}" text-anchor="end">${o.yf?o.yf(v):v}</text>`));
  if(o.zero)g.add(`<line x1="${L}" x2="${W-R}" y1="${Y(0)}" y2="${Y(0)}" stroke="#111" stroke-width="1"/>`);
  if(o.ref!=null)g.add(`<line x1="${L}" x2="${W-R}" y1="${Y(o.ref)}" y2="${Y(o.ref)}" stroke="#111" stroke-width="1"/>`);
  if(x1-x0<=30){for(let m=Math.ceil(x0);m<=x1;m++)if(m%2===0)g.add(`<line class="grid" x1="${X(m)}" x2="${X(m)}" y1="${T}" y2="${H-B}"/><text class="ax" x="${X(m)}" y="${H-B+16}" text-anchor="middle">${MON[m%12]} ${Math.floor(m/12)}</text>`)}
  else for(let m=Math.ceil(x0/12)*12;m<=x1;m+=12)g.add(`<line class="grid" x1="${X(m)}" x2="${X(m)}" y1="${T}" y2="${H-B}"/><text class="ax" x="${X(m)}" y="${H-B+16}" text-anchor="middle">${m/12}</text>`);
  if(o.band){const p=o.band.pts;g.add(`<path d="M${p.map(q=>X(q.x)+','+Y(q.hi)).join('L')}L${p.slice().reverse().map(q=>X(q.x)+','+Y(q.lo)).join('L')}Z" fill="${o.band.fill||'var(--band)'}" stroke="${o.band.stroke||'none'}" stroke-width=".7" opacity="${o.band.op||1}"/>`)}
  o.series.forEach(s=>{if(!s.pts.length)return;g.add(`<path d="M${s.pts.map(p=>X(p.x)+','+Y(p.v)).join('L')}" fill="none" stroke="${s.color}" stroke-width="${s.w||2.5}" ${s.dash?`stroke-dasharray="${s.dash}"`:''} stroke-linejoin="round" stroke-linecap="round"/>`)});
  // end labels, nudged apart
  let labs=o.series.filter(s=>s.label).map(s=>{const p=s.pts[s.pts.length-1];return {t:s.label,c:s.color,x:X(p.x),y:Y(p.v)}}).sort((a,b)=>a.y-b.y);
  for(let i=1;i<labs.length;i++)if(labs[i].y-labs[i-1].y<14)labs[i].y=labs[i-1].y+14;
  labs.forEach(l=>g.add(`<text class="lab" x="${l.x+7}" y="${l.y+4}" fill="${l.c}">${l.t}</text>`));
  g.add(`<line id="${id}h" x1="0" x2="0" y1="${T}" y2="${H-B}" stroke="#111" stroke-width="1" opacity="0"/>`);
  el.innerHTML=g.end()+'<div class="tip"></div>';
  const tip=el.querySelector('.tip'),sv=el.querySelector('svg'),hl=el.querySelector('#'+id+'h');
  sv.addEventListener('mousemove',e=>{const r=sv.getBoundingClientRect(),px=(e.clientX-r.left)/r.width*W;let m=Math.round(x0+(px-L)/(W-L-R)*(x1-x0));if(m<x0||m>x1){tip.style.display='none';hl.setAttribute('opacity',0);return}
    hl.setAttribute('x1',X(m));hl.setAttribute('x2',X(m));hl.setAttribute('opacity',.35);
    const rows=o.tip?o.tip(m):o.series.map(s=>{const p=s.pts.find(p=>p.x===m);return p&&s.name?`<span style="color:${s.color}">●</span> ${s.name}: ${o.vf?o.vf(p.v):p.v}`:''}).filter(Boolean);
    if(!rows.length){tip.style.display='none';return}
    tip.innerHTML=`<b>${MON[m%12]} ${Math.floor(m/12)}</b><br>`+rows.join('<br>');tip.style.display='block';
    const tx=(X(m)/W)*r.width;tip.style.left=Math.min(tx+14,r.width-200)+'px';tip.style.top='20px'});
  sv.addEventListener('mouseleave',()=>{tip.style.display='none';hl.setAttribute('opacity',0)});
}
const P=(arr,from)=>arr.filter(p=>!from||mi(p.d)>=mi(from)).map(p=>({x:mi(p.d),v:p.v}));
const split=pts=>[pts.filter(p=>p.x<=QI),pts.filter(p=>p.x>=QI)];
function table(id,head,rows){document.getElementById(id).innerHTML='<table><thead><tr>'+head.map(h=>`<th>${h}</th>`).join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>`<td>${c}</td>`).join('')+'</tr>').join('')+'</tbody></table>'}
const gapAvg=(a,n=6)=>avg(a.gap.filter(p=>mi(p.d)<=QI).slice(-n).map(p=>p.v));
const gapNow=a=>avg(a.gap.filter(p=>mi(p.d)>QI).map(p=>p.v));

function tiles(){const a=D.areas[A],u=D.areas.US,p24=a.proj[a.proj.length-1];
  const t=[[fx(a.share_now,1)+'%',`of private-sector jobs in ${IN[A]} are in the most AI-exposed fifth of industries${A==='US'?'':' (United States: '+fx(u.share_now,1)+'%)'}. Measured, year ending ${mll(QL)}.`],
   [sg(gapAvg(a),1)+' <small>pts/yr</small>',`growth of those jobs relative to all other jobs, per year${A==='US'?'':' (United States: '+sg(gapAvg(u),1)+')'}. Measured, six months to ${mll(QL)}.`],
   [sg(gapNow(a),1)+' <small>pts/yr</small>',`the same gap as a current estimate for the months after ${mll(QL)} through ${mll(CL)}, give or take ${fx(1.28*a.now_rmse,1)}.`],
   [fx(100-p24.hi,0)+'% to '+fx(100-p24.lo,0)+'%',`projected relative shrinkage of AI-exposed jobs by ${mll(p24.d)}, against all other jobs, since November 2022.`]];
  $('#tiles').innerHTML=t.map(x=>`<div class="tile"><b>${x[0]}</b><span>${x[1]}</span></div>`).join('')}
function c1(){const ser=[];AR.forEach(k=>{const [m,n]=split(P(D.areas[k].share,'2019-12'));ser.push({name:SHORT[k]+' (measured)',color:COL[k],pts:m,w:k===A?3.5:2},{name:SHORT[k]+' (current estimate)',color:COL[k],pts:n,dash:'5 4',w:k===A?3.5:2,label:SHORT[k]})});
  lineChart('c1',{series:ser,yf:v=>v+'%',vf:v=>fx(v,2)+'%',tip:m=>AR.map(k=>{const p=D.areas[k].share.find(p=>mi(p.d)===m);return p?`<span style="color:${COL[k]}">●</span> ${SHORT[k]}: ${fx(p.v,2)}%${m>QI?' (est.)':''}`:''}).filter(Boolean)});
  $('#lg1').innerHTML=AR.map(k=>`<span><i class="line" style="background:${COL[k]}"></i>${SHORT[k]}</span>`).join('');
  const ds=D.areas.US.share.filter(p=>mi(p.d)>=mi('2022-11')&&(+p.d.slice(5,7))%3===0||p.d===CL).map(p=>p.d);
  table('t1',['Month'].concat(AR.map(k=>SHORT[k])),ds.map(d=>[ml(d)+(mi(d)>QI?' (est.)':'')].concat(AR.map(k=>fx(at(D.areas[k].share,d),2)+'%'))));
  const a=D.areas[A],b=at(a.share,'2022-11');
  $('#mixtxt').innerHTML=`In ${IN[A]}, that group held ${fx(b,1)}% of private-sector jobs in the year ending November 2022, the month ChatGPT was released, and ${fx(a.share_now,1)}% in the year ending ${mll(QL)}. ${A==='US'?'':`The national figure is ${fx(D.areas.US.share_now,1)}%, which puts ${IN[A]} at ${a.exp_index} on an index where the United States is 100.`}`}
function c2(){const a=D.areas[A];const [hm,hn]=split(P(a.yoyH,'2022-01')),[rm,rn]=split(P(a.yoyR,'2022-01'));
  lineChart('c2',{zero:true,series:[{color:'var(--s574)',pts:rm},{color:'var(--s574)',pts:rn,dash:'5 4',label:'All other'},{color:'var(--s75)',pts:hm,w:3},{color:'var(--s75)',pts:hn,dash:'5 4',w:3,label:'AI-exposed'}],yf:v=>v+'%',
   tip:m=>{const h=a.yoyH.find(p=>mi(p.d)===m),r=a.yoyR.find(p=>mi(p.d)===m);return h?[`<span style="color:var(--s75)">●</span> AI-exposed: ${sg(h.v,1)}%`,`<span style="color:var(--s574)">●</span> All other: ${sg(r.v,1)}%`,`Gap: ${sg(h.v-r.v,1)} pts${m>QI?' (est.)':''}`]:[]}});
  const ds=a.yoyH.filter(p=>mi(p.d)>=mi('2022-12')&&((+p.d.slice(5,7))%3===0||mi(p.d)>QI)).map(p=>p.d);
  table('t2',['Month','AI-exposed industries','All other industries','Gap'],ds.map(d=>{const h=at(a.yoyH,d),r=at(a.yoyR,d);return [ml(d)+(mi(d)>QI?' (est.)':''),sg(h,1)+'%',sg(r,1)+'%',sg(h-r,1)+' pts']}));
  const h=at(a.yoyH,QL),r=at(a.yoyR,QL);
  $('#flowtxt').innerHTML=`In ${IN[A]}, jobs in the most AI-exposed industries changed ${sg(h,1)}% in the year to ${mll(QL)}, while jobs in all other industries changed ${sg(r,1)}%. Since November 2022, the first group is ${sg(a.hi_chg,1)}% and the second ${sg(a.rest_chg,1)}%. The gap opened in 2023 and has ${Math.abs(gapAvg(a)-avg(a.gap.filter(p=>p.d.startsWith('2024')).map(p=>p.v)))<0.6?'held at a similar size since':(gapAvg(a)<avg(a.gap.filter(p=>p.d.startsWith('2024')).map(p=>p.v))?'widened since 2024':'narrowed since 2024')}.`;
  const im=avg(a.implied.slice(-6).map(p=>p.v)),ga=gapAvg(a);
  $('#mixcall').innerHTML=A==='US'?`<strong>The national pattern.</strong> Across the United States, jobs in the most AI-exposed industries have grown ${fx(Math.abs(ga),1)} percentage points a year ${ga<0?'slower':'faster'} than all other jobs over the six months to ${mll(QL)}.`:`<strong>How much is Portland's mix, and how much is Portland?</strong> If every industry in ${IN[A]} had simply grown at its national rate, the gap would be ${sg(im,1)} points a year. The measured gap is ${sg(ga,1)}. The difference, ${sg(ga-im,1)} points, is local: AI-exposed industries are ${ga<im?'doing worse':'doing better'} here than the same industries nationally.`}
function c3(){const a=D.areas[A],rel=P(a.rel,'2022-11'),[m,n]=split(rel),last=rel[rel.length-1];
  const pj=[{x:last.x,v:last.v}].concat(a.proj.map(p=>({x:mi(p.d),v:p.v}))),bd=[{x:last.x,lo:last.v,hi:last.v}].concat(a.proj.map(p=>({x:mi(p.d),lo:p.lo,hi:p.hi})));
  const cv=[{x:last.x,v:last.v}].concat(a.proj_curve.map((v,i)=>({x:last.x+i+1,v})));
  const ser=[];if(A!=='US')ser.push({color:'#999',pts:P(D.areas.US.rel,'2022-11').filter(p=>p.x<=QI),w:1.5});
  ser.push({color:'var(--ink2)',pts:cv,dash:'2 4',w:2},{color:'var(--purple-deep)',pts:pj,w:2.5,label:fx(pj[pj.length-1].v,0)},{color:'var(--s75)',pts:m,w:3.5},{color:'var(--s75)',pts:n,dash:'5 4',w:3.5});
  $('#lg3us').style.display=A==='US'?'none':'';
  lineChart('c3',{h:420,ref:100,series:ser,band:{pts:bd,fill:'var(--band)',stroke:'var(--purple)'},right:60,
   tip:x=>{const r=a.rel.find(p=>mi(p.d)===x);if(r)return [`${SHORT[A]}: ${fx(r.v,1)}${x>QI?' (current estimate)':' (measured)'}`];const p=a.proj.find(p=>mi(p.d)===x);return p?[`Projection: ${fx(p.v,1)}`,`Range: ${fx(p.lo,1)} to ${fx(p.hi,1)}`,`If curve continued: ${fx(a.proj_curve[x-last.x-1],1)}`]:[]}});
  const rows=a.rel.filter(p=>mi(p.d)>=mi('2022-11')&&((+p.d.slice(5,7))%6===0||p.d===CL||p.d==='2022-11')).map(p=>[ml(p.d),mi(p.d)>QI?'Current estimate':'Measured',fx(p.v,1),'','']);
  a.proj.forEach((p,i)=>{if((i+1)%6===0)rows.push([ml(p.d),'Projection',fx(p.v,1),fx(p.lo,1)+' to '+fx(p.hi,1),fx(a.proj_curve[i],1)])});
  table('t3',['Month','Kind','Index','Range of likely outcomes','If the recent curve continued'],rows);
  const p12=a.proj[11],p24=a.proj[23],bt=a.bt[a.proj_model==='straight trend'?'1':'2'],bq=a.bt[a.proj_model==='straight trend'?'2':'1'];
  const shape={flattening:'The line has been flattening: the relative decline was steeper in 2023 and 2024 than it has been since. On this evidence the trend has not been compounding.',steepening:'The line has been steepening: the relative decline is faster now than it was a year or two ago, which is what a compounding effect would look like.','no clear curve':'The line shows no clear curve either way; it has moved at a roughly steady pace.'}[a.shape];
  $('#headtxt').innerHTML=`By ${mll(CL)}, jobs in the most AI-exposed industries in ${IN[A]} stood at an estimated ${fx(last.v,1)} relative to all other jobs, where November 2022 is 100. If the pace of the last three years holds, the index reaches ${fx(p12.v,0)} by ${mll(p12.d)} (likely range ${fx(p12.lo,0)} to ${fx(p12.hi,0)}) and ${fx(p24.v,0)} by ${mll(p24.d)} (likely range ${fx(p24.lo,0)} to ${fx(p24.hi,0)}). ${shape}`;
  $('#headnote').innerHTML=`Why a straight trend, when the dotted line shows the curve: both were tested against the past. Starting from each month since late 2022, each method projected ahead using only what was known then. One year out, the straight trend typically missed by ${fx(bt['12'][0],1)}% and the curved trend by ${fx(bq['12'][0],1)}%; two years out, by ${fx(bt['24'][0],1)}% and ${fx(bq['24'][0],1)}%. The straight trend has earned more confidence, so it sets the projection and the shaded range. The curve is shown so its direction can be seen, and will take over if it starts testing better. These tests use ${bt['12'][1]} one-year and ${bt['24'][1]} two-year trials, a short record that includes the pandemic's aftermath.`}
function c4(){const a=D.areas[A],rows=a.inds,W=1040,rh=44,L=380,R=40,T=26,H=T+rows.length*rh+8;
  const vs=rows.flatMap(r=>[r.chg,r.us]).filter(v=>v!=null),lo=Math.min(-5,...vs),hi=Math.max(5,...vs),tk=nice(lo,hi,6),a0=tk[0],a1=tk[tk.length-1],X=v=>L+(v-a0)/(a1-a0)*(W-L-R);
  const g=svg(W,H);tk.forEach(v=>g.add(`<line class="grid" x1="${X(v)}" x2="${X(v)}" y1="${T-6}" y2="${H-6}"/><text class="ax" x="${X(v)}" y="14" text-anchor="middle">${sg(v,0)}%</text>`));
  g.add(`<line x1="${X(0)}" x2="${X(0)}" y1="${T-6}" y2="${H-6}" stroke="#111"/>`);
  rows.forEach((r,i)=>{const y=T+i*rh;const nm=r.n.length>52?r.n.slice(0,50)+'…':r.n;
    g.add(`<g class="barrow"><text x="${L-10}" y="${y+16}" text-anchor="end" style="font-weight:600">${nm}</text><text x="${L-10}" y="${y+31}" text-anchor="end" style="fill:var(--ink2);font-size:11px">${fx(r.sh,1)}% of local jobs in Nov 2022</text>`);
    g.add(`<rect x="${Math.min(X(0),X(r.chg))}" y="${y+4}" width="${Math.abs(X(r.chg)-X(0))}" height="15" fill="var(--s75)"/><text x="${r.chg<0?X(r.chg)-5:X(r.chg)+5}" y="${y+16}" text-anchor="${r.chg<0?'end':'start'}">${sg(r.chg,1)}%</text>`);
    if(A!=='US'&&r.us!=null)g.add(`<rect x="${Math.min(X(0),X(r.us))}" y="${y+21}" width="${Math.abs(X(r.us)-X(0))}" height="11" fill="#999"/><text x="${r.us<0?X(r.us)-5:X(r.us)+5}" y="${y+31}" text-anchor="${r.us<0?'end':'start'}" style="fill:var(--ink2);font-size:11px">${sg(r.us,1)}%</text>`);
    g.add('</g>')});
  $('#c4').innerHTML=g.end();
  table('t4',['Industry','Share of local jobs, Nov 2022',SHORT[A]+', change since Nov 2022','United States, change since Nov 2022'],rows.map(r=>[r.n,fx(r.sh,1)+'%',sg(r.chg,1)+'%',sg(r.us,1)+'%']))}
function c5(){lineChart('c5',{floor0:true,series:AR.map(k=>({name:SHORT[k],color:COL[k],pts:P(D.areas[k].dis),w:k===A?3.5:2,label:SHORT[k]})),yf:v=>v+'%',vf:v=>fx(v,2)+'%'});
  $('#lg5').innerHTML=AR.map(k=>`<span><i class="line" style="background:${COL[k]}"></i>${SHORT[k]}</span>`).join('');
  const ds=D.areas.US.dis.filter(p=>(+p.d.slice(5,7))%6===0).map(p=>p.d);table('t5',['Month'].concat(AR.map(k=>SHORT[k])),ds.map(d=>[ml(d)].concat(AR.map(k=>fx(at(D.areas[k].dis,d),2)+'%'))));
  const v=k=>D.areas[k].dis[D.areas[k].dis.length-1].v;
  $('#churntxt').innerHTML=`By ${mll(QL)}, that share was ${fx(v('MULT'),1)}% in the City of Portland, ${fx(v('MSA'),1)}% in the metro, ${fx(v('OR'),1)}% in Oregon and ${fx(v('US'),1)}% nationally.`}
function c6(){const b=D.btos,dx=d=>mi(d)+((+d.slice(8,10))-1)/30,S=(arr)=>arr.map(p=>({x:dx(p.d),v:p.v}));
  const band=b.or_now.map(p=>({x:dx(p.d),lo:p.v-1.645*p.se,hi:p.v+1.645*p.se}));
  lineChart('c6',{h:340,series:[{color:'var(--ink)',pts:S(b.us_next),dash:'5 4',w:1.8},{color:'var(--s14)',pts:S(b.or_next),dash:'5 4',w:1.8},{name:'United States',color:'var(--ink)',pts:S(b.us_now),w:3,label:'United States'},{name:'Oregon',color:'var(--s14)',pts:S(b.or_now),w:3,label:'Oregon'}],band:{pts:band,fill:'#F4E7C8',op:.7},yf:v=>v+'%',
   tip:m=>{const f=arr=>arr.filter(p=>mi(p.d)===m).pop();const u=f(b.us_now),o=f(b.or_now),un=f(b.us_next),on=f(b.or_next);return u?[`<span style="color:var(--s14)">●</span> Oregon: ${fx(o.v,1)}% (±${fx(1.645*o.se,1)}); expect in six months ${fx(on.v,1)}%`,`● United States: ${fx(u.v,1)}%; expect in six months ${fx(un.v,1)}%`]:[]}});
  table('t6',['Survey period ending','Oregon, used AI','Oregon, margin of error','Oregon, expect to in six months','United States, used AI','United States, expect to in six months'],b.us_now.filter((p,i)=>i%2===0||i===b.us_now.length-1).map(p=>{const o=b.or_now.find(q=>q.d===p.d)||{},on=b.or_next.find(q=>q.d===p.d)||{},un=b.us_next.find(q=>q.d===p.d)||{};return [p.d,fx(o.v,1)+'%','±'+fx(1.645*o.se,1),fx(on.v,1)+'%',fx(p.v,1)+'%',fx(un.v,1)+'%']}));
  const u0=b.us_now[0],u1=b.us_now[b.us_now.length-1],o0=b.or_now[0],o1=b.or_now[b.or_now.length-1],on=b.or_next[b.or_next.length-1];
  $('#adopttxt').innerHTML=`In the two weeks ending ${mll(u1.d.slice(0,7)).replace(' ',' '+(+u1.d.slice(8,10))+', ')}, ${fx(u1.v,1)}% of businesses nationally said they had used AI, up from ${fx(u0.v,1)}% a year earlier. In Oregon the figure was ${fx(o1.v,1)}%, up from ${fx(o0.v,1)}%, and ${fx(on.v,1)}% of Oregon businesses expect to be using AI in six months. Oregon's figure rests on a smaller sample, so it carries a margin of error of about ${fx(1.645*o1.se,0)} points and moves around from one survey to the next. This panel is the page's reading of how far the cause being studied has spread; the panels above are the effects being looked for.`;
  $('#hcnote').innerHTML=`The same survey asks businesses what AI did to their staffing over the prior six months. Nationally, in the period ending ${u1.d}, among businesses that answered, ${fx(b.headcount.Decreased,1)}% said it decreased their headcount, ${fx(b.headcount.Increased,1)}% said it increased it, and ${fx(b.headcount['No change'],0)}% said no change. On hiring, ${fx(b.hiring.Decreased,1)}% said AI decreased new hires and ${fx(b.hiring.Increased,1)}% said it increased them.`}
function c7(){const b=D.btos,all=b.sectors.filter(s=>s[A]!=null),tw=all.reduce((s,p)=>s+p[A+'_w'],0),pts=all.filter(p=>p[A+'_w']/tw>=0.008),W=1040,H=420,L=56,R=30,T=16,B=44;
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
  table('t7',['Sector','Businesses using AI (national)','Job growth, '+SHORT[A]],pts.slice().sort((a,b)=>b.adopt-a.adopt).map(p=>[p.n,fx(p.adopt,1)+'%',sg(p[A],1)+'%']));
  const c=b.corr[A],str=Math.abs(c.r)<.2?'almost no relationship':Math.abs(c.r)<.45?'a weak relationship':'a clear relationship';
  $('#sectxt').innerHTML=`Goldman Sachs compares each sector's AI adoption with its labor market. Doing the same for ${IN[A]} shows ${str} so far: weighted by jobs, the correlation between a sector's adoption rate and its job growth is ${sg(c.r,2)} (0 is none, −1 is a perfect inverse). ${c.r<-.2?'Sectors with more AI use have tended to grow more slowly, though the pattern rests on a handful of sectors.':'Sectors with more AI use are not, as a group, growing more slowly than the rest.'}`;
  $('#secsrc').innerHTML=A==='MULT'?`Job growth is measured from county payroll records through ${mll(QL)}.`:`Job growth is from the monthly payroll survey through ${mll(CL)}; the latest months are preliminary.`}
function texts(){const a=D.areas[A];$$('.an').forEach(e=>e.textContent=SHORT[A]);$$('.ql').forEach(e=>e.textContent=mll(QL));$$('.cl').forEach(e=>e.textContent=mll(CL));$$('.bl').forEach(e=>e.textContent=D.btos.latest);$$('.gen').forEach(e=>e.textContent=D.meta.generated);
  $('#geonote').textContent=A==='MULT'?'City figures use Multnomah County payroll records.':A==='MSA'?'Seven-county Portland-Vancouver-Hillsboro area.':'';
  $('#causetxt').innerHTML=`In every place shown here the gap was already open in 2023, within months of ChatGPT's release, so AI cannot be assumed to be the whole explanation. The page reports the pattern and leaves the cause open.`;
  $('#tunetxt').innerHTML=`For ${IN[A]}, the current estimate has missed the measured gap by about ${fx(a.now_rmse,1)} percentage points, typically, across ${a.now_n} past trials. That track record is rebuilt from published history, which includes later revisions, so it is somewhat kinder than a live record would be. Beginning with this release, each month's estimates are saved so that a true live record accumulates.`}
function draw(){tiles();texts();c1();c2();c3();c4();c5();c6();c7()}
$('#geo').innerHTML=AR.map(k=>`<button data-a="${k}" aria-pressed="${k===A}">${SHORT[k]}</button>`).join('');
$('#geo').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;A=b.dataset.a;$$('#geo button').forEach(x=>x.setAttribute('aria-pressed',x===b));draw()});
document.addEventListener('click',e=>{const b=e.target.closest('.tbtn');if(!b)return;const t=document.getElementById(b.dataset.t);t.hidden=!t.hidden;b.textContent=t.hidden?'Show table':'Hide table'});
draw();
</script></body></html>"""

html = HTML.replace('__CSS__', CSS + EXTRA_CSS).replace('__DATA__', json.dumps(D, separators=(',', ':'))).replace('__HOUSING__', housing_url)
os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
open(out_path, 'w').write(html)
print('wrote', out_path, len(html))

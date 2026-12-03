"""Builds audit.html: the methods, data sources, assumptions and diagnostics behind the Job Trends page, written for an economist.
Usage: python3 08b_build_audit.py data/jobs_data.json site_css.txt audit.html jobs.html"""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
data_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'data', 'jobs_data.json')
css_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'site_css.txt')
out_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', 'audit.html')
jobs_url = sys.argv[4] if len(sys.argv) > 4 else 'jobs.html'
D = json.load(open(data_path)); M = D['meta']; B = D['btos']; A = D['areas']
MON = ['January','February','March','April','May','June','July','August','September','October','November','December']
ml = lambda d: MON[int(d[5:7]) - 1] + ' ' + d[:4]
sg = lambda v, n=1: '' if v is None else ('+' if v > 0 else '−' if v < 0 else '') + f'{abs(v):.{n}f}'
QL, CL = ml(M['qlast']), ml(M['ceslast'])
yrs = ((int(M['qlast'][:4]) - 2022) * 12 + int(M['qlast'][5:7]) - 11) / 12
def val(arr, d):
    return next((p['v'] for p in arr if p['d'] == d), None)
# --- diagnostics table, one row per place ---
rows = []
for k, a in A.items():
    h = val(a['idxH'], M['qlast']); r = val(a['idxR'], M['qlast'])
    deg = '1' if a['proj_model'] == 'straight trend' else '2'; bt = a['bt']
    rows.append(f"<tr><td>{a['name']}</td><td>{a['coverage']:.0f}%</td><td>{sg(h-100)}%</td><td>{sg(((h/100)**(1/yrs)-1)*100)}%</td><td>{sg(r-100)}%</td>"
                f"<td>{a['lam']}</td><td>{a['now_rmse']:.2f}</td><td>{'linear' if deg=='1' else 'quadratic'}</td>"
                f"<td>{bt['1']['12'][0]:.2f} / {bt['2']['12'][0]:.2f}</td><td>{bt['1']['24'][0]:.2f} / {bt['2']['24'][0]:.2f}</td><td>{bt[deg]['12'][1]} / {bt[deg]['24'][1]}</td></tr>")
DIAG = ''.join(rows)
# --- sector table for the adoption illustration ---
srow = []
for s in sorted(B['sectors'], key=lambda s: -s['adopt']):
    srow.append(f"<tr><td>{s['n']}</td><td>{s['adopt']:.1f}%</td><td>{sg(s.get('US'),2) if s.get('US') is not None else ''}</td>"
                f"<td>{sg(s['b'],3) if s.get('b') is not None else 'pooled'}</td><td>{s['bse']:.3f}</td><td>{s.get('bn','')}</td></tr>" if s.get('bse') is not None else
                f"<tr><td>{s['n']}</td><td>{s['adopt']:.1f}%</td><td>{sg(s.get('US'),2) if s.get('US') is not None else ''}</td><td colspan='3'>cross-sector slope used</td></tr>")
SECT = ''.join(srow)
arow = []
for k, o in D.get('age', {}).items():
    if k in A and 'y' in o:
        y = o['y']; arow.append(f"<tr><td>{A[k]['name']}</td><td>{y['q'][-1].replace('-',' ')}</td><td>{y['nH']:,}</td><td>{sg(y['H'][-1]-100)}%</td><td>{sg(y['R'][-1]-100)}%</td></tr>")
AGE = ''.join(arow)
nmap = sum(1 for c in D['map']['counties'].values() if c['ok']) if D.get('map') else 0
sc = B['scen']
CSS = open(css_path).read() + """
main.audit{max-width:1000px}
.audit h2{margin-top:44px;border-top:2px solid var(--ink);padding-top:14px}
.audit h3{margin-top:26px}
.audit p,.audit li{max-width:78ch}
.audit .eq{font:15px/1.6 ui-monospace,Menlo,Consolas,monospace;background:var(--wash);border-left:4px solid var(--purple);padding:10px 14px;margin:10px 0;overflow-x:auto;white-space:pre-wrap}
.audit table{font-size:13.5px}.audit table.diag td,.audit table.diag th{padding-left:6px;padding-right:6px;white-space:nowrap}.audit table.diag th{white-space:normal}.audit td,.audit th{vertical-align:top}
.audit table td:first-child,.audit table th:first-child{text-align:left}
.audit .stance{background:var(--wash);border-left:6px solid var(--gold);padding:14px 18px;margin:18px 0}
.audit nav.toc{columns:2;font-size:15px;margin:14px 0 0}.audit nav.toc a{display:block;padding:2px 0}
@media(max-width:640px){.audit nav.toc{columns:1}}
"""
HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Envision Portland Trends: Job Trends audit</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Zilla+Slab:wght@400;600;700&family=Libre+Franklin:wght@400;500;600&display=swap" rel="stylesheet">
<style>__CSS__</style></head>
<body>
<header class="top"><div class="bar"><nav aria-label="Back"><a href="__JOBS__">&larr; Back to Job Trends</a></nav></div></header>
<main class="audit" id="top">
<div class="hero"><div class="eyebrow">Job Trends &middot; Audit</div>
<h1>Methods, data and assumptions</h1>
<p class="welcome">This page documents how every figure on the Job Trends page is produced, so that an economist can check the reasoning, reproduce the numbers from public files, and judge how much weight they can bear. It is regenerated with the page each month. Measured data run through __QL__; the current estimate runs through __CL__; compiled __GEN__.</p></div>

<div class="stance"><p style="margin:0"><strong>What is and is not claimed.</strong> The Job Trends page is a conditional exercise. Three research groups (the Stanford Digital Economy Lab, the Yale Budget Lab and Goldman Sachs) have published ways of looking for AI's footprint in U.S. labor-market data. This project applies those published approaches, with the adaptations set out below, to public records for ten counties, Oregon and the United States. It reports what the local records look like <em>if those models are right about which work AI reaches first</em>. It does not test the models, does not identify a causal effect of AI, and has not been reviewed or endorsed by any of the three organizations. Every adaptation is this project's own and is listed in section 12.</p></div>

<nav class="toc" aria-label="Contents">
<a href="#s1">1. Data sources</a><a href="#s2">2. The jobs panel</a><a href="#s3">3. Exposure classification</a><a href="#s4">4. Indexes, rates and direction</a><a href="#s5">5. Current estimate</a><a href="#s6">6. Projection and its range</a>
<a href="#s7">7. Ages 22 to 24</a><a href="#s8">8. Mix-change index</a><a href="#s9">9. Local mix versus local performance</a><a href="#s10">10. Adoption illustration</a><a href="#s11">11. Diagnostics by place</a><a href="#s12">12. Departures from the source methods</a><a href="#s13">13. Known limitations</a><a href="#s14">14. Independent check</a><a href="#s15">15. Reproduction and references</a></nav>

<h2 id="s1">1. Data sources</h2>
<div class="tw"><table class="wide"><thead><tr><th>Source</th><th>What is used</th><th>Geography</th><th>Frequency and lag</th><th>Used for</th></tr></thead><tbody>
<tr><td><a href="https://www.bls.gov/cew/" target="_blank" rel="noopener">BLS Quarterly Census of Employment and Wages</a> (QCEW)</td><td class="l">Monthly employment levels, private ownership, four-digit NAICS, with three-digit, sector and total rows. Open-data CSV files by area and quarter.</td><td class="l">County, state, U.S.</td><td class="l">Quarterly release, about five months after the quarter. Not seasonally adjusted. Through __QL__.</td><td class="l">All measured job figures</td></tr>
<tr><td><a href="https://www.bls.gov/ces/" target="_blank" rel="noopener">BLS Current Employment Statistics</a> (CES), national and state-and-area</td><td class="l">All-employee series by supersector and available detail, not seasonally adjusted, used as twelve-month growth rates.</td><td class="l">U.S., Oregon, Portland-Vancouver-Hillsboro MSA</td><td class="l">Monthly, about three to five weeks. Latest months preliminary; benchmarked annually. Through __CL__.</td><td class="l">Current estimate; sector growth in the adoption view</td></tr>
<tr><td><a href="https://lehd.ces.census.gov/data/" target="_blank" rel="noopener">Census Quarterly Workforce Indicators</a> (QWI)</td><td class="l">Beginning-of-quarter employment (Emp), private ownership, three-digit NAICS, age groups 22&ndash;24 and all ages, both sexes. Bulk files. Only cells with status flag 1 or 9 are kept.</td><td class="l">County; Oregon</td><td class="l">Quarterly, about nine months.</td><td class="l">Ages 22 to 24 view</td></tr>
<tr><td><a href="https://www.census.gov/hfp/btos/" target="_blank" rel="noopener">Census Business Trends and Outlook Survey</a> (BTOS)</td><td class="l">Share of businesses answering yes to using AI in producing goods or services in the last two weeks, with published standard errors. Latest collection ends __BL__.</td><td class="l">U.S., state, sector (national)</td><td class="l">Biweekly.</td><td class="l">Adoption view</td></tr>
<tr><td><a href="https://www.census.gov/programs-surveys/cps.html" target="_blank" rel="noopener">Current Population Survey</a>, basic monthly files</td><td class="l">Employed respondents' detailed industry and occupation codes and composite weights, three most recent months pooled.</td><td class="l">U.S.</td><td class="l">Monthly.</td><td class="l">Mapping occupation exposure to industries; typical jobs</td></tr>
<tr><td>Eloundou, Manning, Mishkin and Rock, <a href="https://www.science.org/doi/10.1126/science.adj0998" target="_blank" rel="noopener">"GPTs are GPTs"</a> (Science, 2024), replication file</td><td class="l">Occupation-level exposure, the GPT-4-rated &beta; measure (direct exposure plus half of exposure requiring complementary software), averaged to six-digit SOC.</td><td class="l">U.S. occupations</td><td class="l">Fixed.</td><td class="l">Exposure scores</td></tr>
</tbody></table></div>
<p>Jobs are counted where the job is located, not where the worker lives. Only private-sector jobs are included. County records are the smallest geography published with industry detail, so Portland is represented by Multnomah County.</p>

<h2 id="s2">2. The jobs panel</h2>
<p>For each area the panel holds monthly private employment by four-digit NAICS industry from January 2019. Two rules deal with disclosure suppression, which otherwise creates spurious jumps when an industry's detail appears or disappears.</p>
<ul><li><strong>Balanced cells.</strong> A county-industry cell is kept at four-digit detail only if it is disclosed in every month from January 2022 to the latest quarter.</li>
<li><strong>Remainders.</strong> Where a three-digit industry is itself disclosed in every month, employment not covered by its retained four-digit cells is carried as an "other" pseudo-industry for that three-digit code (floored at zero). The same is done once more at the sector level. Remainders are scored for exposure at the coarser level (section 3).</li></ul>
<p>The coverage column in section 11 is the share of each area's total private employment in the latest month that the panel accounts for after these rules. Where one or two employers make up an industry and even the coarser totals are withheld, those jobs are absent. Data centers in Crook County are the main known case.</p>

<h2 id="s3">3. Exposure classification</h2>
<p>The Stanford and Yale analyses classify <em>occupations</em>. County records have no occupation detail, so exposure is carried to <em>industries</em>:</p>
<div class="eq">x_i = &Sigma;_o  w_io &middot; &beta;_o  /  &Sigma;_o w_io</div>
<p>where &beta;<sub>o</sub> is the Eloundou et al. score for occupation <i>o</i> and w<sub>io</sub> is the weighted count of employed CPS respondents in Census industry <i>i</i> and occupation <i>o</i>. Census industry codes are mapped to NAICS by the Census crosswalk; a four-digit NAICS industry takes the score of the most specific matching prefix (four-digit, then three-digit, then sector), with 2022 NAICS codes bridged to their 2017 predecessors where the crosswalk still uses the older code.</p>
<p>Industries are then ranked by x<sub>i</sub> and cut into fifths of U.S. private employment, using average employment in the twelve months ending November 2022. The top fifth is the group the page calls <strong>AI-exposed</strong>. The threshold this month is x &ge; __CUT__, and the group held about 21% of U.S. private jobs in November 2022. Everything else is "all other jobs". The classification is fixed nationally and applied identically to every area. Its largest members are management of companies, computer systems design, management and technical consulting, banking, architecture and engineering, insurance agencies and carriers, private colleges and universities, legal services, accounting, scientific research, software publishing, telecommunications and data processing.</p>
<p>Two consequences should be kept in mind. First, exposure in this literature means that a large share of an occupation's tasks could in principle be done faster with a large language model; it does not distinguish substitution from complementarity. Second, the industry mapping is an ecological step: an industry is treated as exposed because of who works in it nationally, and a county's establishments in that industry may employ a different occupational mix.</p>

<h2 id="s4">4. Indexes, rates and direction</h2>
<p>Because QCEW is not seasonally adjusted, levels are trailing twelve-month averages. For group g (AI-exposed, H; all other, R) in area a:</p>
<div class="eq">L_g,t = mean of employment over months t&minus;11 &hellip; t
I_g,t = 100 &middot; L_g,t / L_g,Nov 2022
Rel_t = 100 &middot; (L_H,t / L_R,t) / (L_H,Nov 2022 / L_R,Nov 2022)</div>
<p>November 2022 is the month ChatGPT was released and is the base used by Stanford and Yale. The headline rate is the compound annual rate of I<sub>H</sub> from the base to the latest measured month (__YRS__ years). "Direction" compares the percentage change in I<sub>H</sub> over the latest twelve months with the change over the twelve months before; a difference smaller than half a percentage point is reported as steady. This is a discrete second difference of a twelve-month average and is sensitive to a single unusual year. The headline rates use measured data only.</p>

<h2 id="s5">5. Current estimate</h2>
<p>County records end in __QL__. For later months through __CL__ the page shows an estimate, drawn dashed, built in two steps.</p>
<p><strong>Bridge.</strong> Each four-digit industry is matched to the most detailed CES series available for the source area (the Portland MSA for Multnomah, Washington, Clackamas and Clark counties; Oregon for the other counties and for Oregon; national series for the U.S.). The bridge for group g is the employment-weighted CES twelve-month growth, with weights from the county's own measured mix twelve months earlier:</p>
<div class="eq">b_g,t = &Sigma;_i  s_i,t&minus;12 &middot; y^CES_c(i),t</div>
<p><strong>Calibration.</strong> The bridge misses for reasons specific to each county. Let e<sub>g</sub> be the mean of (measured growth &minus; bridge) over the latest six measured months. The estimate is</p>
<div class="eq">y_g,t = b_g,t + &lambda; &middot; e_g ,      L_g,t = L_g,t&minus;12 &middot; (1 + y_g,t)</div>
<p>with &lambda; chosen from {0, 0.25, 0.5, 0.75, 1} to minimize root-mean-square error of the growth gap (y<sub>H</sub> &minus; y<sub>R</sub>) in a pseudo-out-of-sample test: at every month from December 2022, using only data then measured, predict the next one to four months and compare with what QCEW later reported. &lambda; and the resulting error are re-chosen each month and reported in section 11. The test uses current-vintage data, not the data as first published, so it understates real-time error.</p>

<h2 id="s6">6. Projection and its range</h2>
<p>The shaded range extends log(Rel<sub>t</sub>) 24 months beyond the last estimated month. Two candidates are fitted by least squares to the latest 36 months: a linear trend, and a quadratic that allows the gap to widen or close at a changing rate. Each is back-tested by refitting at every past month on the 36 months then available and scoring the 12- and 24-month-ahead misses. The candidate with the smaller 12-month error is used, and the line is anchored to the last value so that it is continuous.</p>
<div class="eq">band(h) = &plusmn; 1.2816 &middot; s(h)       s(h) = RMSE_12 &middot; h/12  for h &le; 12 ;  RMSE_12 + (RMSE_24 &minus; RMSE_12)(h&minus;12)/12  for h &gt; 12</div>
<p>The band is therefore an 80% range under a normal approximation, with its width set by how badly the same procedure has missed in this place before. It is not a model-based prediction interval. The back-test windows overlap heavily (about three years of history yields the counts in section 11, but far fewer independent observations), and the 36-month fitting window now lies entirely after the base month. A place where the procedure tests poorly, such as Crook County, is shown with a correspondingly wide range. "All other jobs" are extended on a linear trend without a range.</p>
<p><strong>Live scoring.</strong> Each month's estimates and projections are archived. When a later QCEW quarter is published they are scored against it, and those real misses will progressively replace the back-test in setting &lambda;, the choice of trend and the band. The first such scoring is expected when the third quarter of 2026 is published, around March 2027. Until then every accuracy figure on the page is a back-test.</p>

<h2 id="s7">7. Ages 22 to 24</h2>
<p>The Stanford paper's central finding concerns workers aged 22 to 25. The closest public county series is QWI's 22&ndash;24 age group. QWI publishes at three-digit NAICS, so a three-digit industry is treated as AI-exposed when at least half of its national employment falls in the exposed four-digit group. Within each county only industries published in every quarter since the fourth quarter of 2021 are kept; levels are four-quarter averages; the base is the fourth quarter of 2022. This view is measured only. QWI figures carry noise infusion for confidentiality, and the cell counts below show how thin some counties are.</p>
<div class="tw"><table class="wide"><thead><tr><th>Place</th><th>Latest quarter</th><th>Jobs held by ages 22&ndash;24 in AI-exposed industries</th><th>Change since Q4 2022, AI-exposed</th><th>Change since Q4 2022, all other</th></tr></thead><tbody>__AGE__</tbody></table></div>

<h2 id="s8">8. Mix-change index</h2>
<p>The Yale Budget Lab tracks a dissimilarity index of the national occupational mix against a base period. The same index is computed here over each area's four-digit industry shares s<sub>i,t</sub> (twelve-month averages), against December 2022:</p>
<div class="eq">D_t = 50 &middot; &Sigma;_i | s_i,t &minus; s_i,Dec 2022 |</div>
<p>It is the percentage of jobs that would have to change industry to restore the base mix. The index is mechanically larger in small areas, where sampling of employers is lumpy, so levels should not be compared across places of different size; the comparison of interest is each place's slope.</p>

<h2 id="s9">9. Local mix versus local performance</h2>
<p>Under "More detail" the page separates how much of a county's growth gap between the two groups would arise from its industry mix alone. Each local industry is assigned its national twelve-month growth; the weighted gap between the exposed and other groups, using the county's own lagged employment weights, is the mix-implied gap. The difference between the measured local gap and this figure is the part specific to the county. This is a standard shift-share decomposition and carries its usual caveat: the national rate is not an exogenous counterfactual.</p>

<h2 id="s10">10. Adoption illustration</h2>
<p>Goldman Sachs' tracker follows BTOS adoption and compares outcomes across sectors by adoption. The page's third theme does the same and adds a slider. It is labelled an illustration on the page and should be read as one.</p>
<p><strong>Where the circles start.</strong> Horizontal position is the sector's national BTOS adoption, averaged over the three latest collection periods. Vertical position is the sector's twelve-month job growth in the selected area, averaged over the latest six months (CES for the U.S. and Oregon, QCEW sector totals for counties). Across __SCN__ sectors nationally, the employment-weighted least-squares slope of growth on adoption is <strong>__SCB__ &plusmn; __SCSE__</strong> percentage points of annual growth per point of adoption. It is not statistically distinguishable from zero.</p>
<p><strong>How the circles move.</strong> The slider scales every sector's adoption in proportion, up to twice the current national share of __NOW__%. Each sector then moves along its own time-series slope: the least-squares slope, over the roughly __MONTHS__ months for which BTOS publishes sector adoption, of that sector's national twelve-month job growth (less total private growth) on its own adoption. Standard errors are multiplied by &radic;3 as a rough allowance for serial correlation in overlapping twelve-month growth rates, and each slope is shrunk toward the precision-weighted average slope by a normal-normal empirical-Bayes rule. The vertical bars are &plusmn;1.2816 standard errors. The area total is the employment-weighted sum, with errors treated as independent across sectors.</p>
<div class="tw"><table class="wide"><thead><tr><th>Sector</th><th>Businesses using AI</th><th>U.S. job growth, 12-month, %</th><th>Own slope after shrinkage</th><th>Std. error</th><th>Months</th></tr></thead><tbody>__SECT__</tbody></table></div>
<p>A dozen monthly observations of a trending regressor against a trending outcome cannot separate adoption from anything else that moved over the same year. The slopes are national and are applied unchanged to every county. The exercise answers only this: if each sector's most recent co-movement continued as adoption rose, what would it imply for this place's mix.</p>

<h2 id="s11">11. Diagnostics by place</h2>
<div class="tw"><table class="wide diag"><thead><tr><th>Place</th><th>Coverage</th><th>AI-exposed change</th><th>Per year</th><th>All other change</th><th>&lambda;</th><th>Estimate RMSE</th><th>Trend</th><th>12-mo RMSE lin / quad</th><th>24-mo RMSE lin / quad</th><th>n 12 / 24</th></tr></thead><tbody>__DIAG__</tbody></table></div>
<p class="note">Coverage: share of total private employment in the panel. Changes are from November 2022 to the latest measured month, on twelve-month averages. &lambda;: calibration weight (section 5). Estimate RMSE: root-mean-square error of the current estimate of the growth gap, in percentage points, one to four months ahead. Back-test RMSE: 12- and 24-month-ahead projection error in log points &times;100, for the linear and quadratic candidates; n is the number of overlapping back-test origins.</p>
<p>The statewide map shows __NMAP__ counties. A county is drawn only if its AI-exposed group held at least 150 jobs at the base and the series is complete; others are grey. Counties outside the ten selected show measured values only, held flat over the estimate months.</p>

<h2 id="s12">12. Departures from the source methods</h2>
<div class="tw"><table class="wide"><thead><tr><th>Source</th><th>What the source does</th><th>What this project does instead, and why</th></tr></thead><tbody>
<tr><td><a href="https://digitaleconomy.stanford.edu/publication/canaries-in-the-coal-mine/" target="_blank" rel="noopener">Brynjolfsson, Chandar and Chen</a>, "Canaries in the Coal Mine?" (Stanford Digital Economy Lab, 2025)</td><td class="l">Uses worker-level payroll records from a large private processor to compare employment by occupational exposure quintile and age, with firm-level controls.</td><td class="l">Uses public establishment records, which have industry but not occupation, so exposure is assigned by industry; compares the top fifth with all other industries; uses the 22&ndash;24 age group from QWI at three-digit detail; has no firm controls.</td></tr>
<tr><td><a href="https://budgetlab.yale.edu/topic/artificial-intelligence" target="_blank" rel="noopener">Yale Budget Lab</a>, labor-market tracking of AI</td><td class="l">Tracks the dissimilarity of the national occupational mix from CPS, alongside exposure and usage measures.</td><td class="l">Computes the same index over industry shares from QCEW for each area, because CPS samples are too small for counties.</td></tr>
<tr><td><a href="https://www.gspublishing.com/content/research/en/reports/2026/09/01/d55f74c5-6e25-4bc3-98e4-dac4da447611.html" target="_blank" rel="noopener">Goldman Sachs</a>, "AI Adoption Tracker"</td><td class="l">Tracks BTOS adoption and relates adoption and exposure by industry to labor-market outcomes nationally.</td><td class="l">Uses the same public survey; the sector comparison, the sector-own slopes and the slider are this project's construction and are not taken from Goldman's models, which are not public in full.</td></tr>
</tbody></table></div>

<h2 id="s13">13. Known limitations</h2>
<ul>
<li><strong>No causal identification.</strong> There is no control group, no instrument and no test of pre-trends. In most of the places shown the gap between the two groups was already opening during 2023, which is early for AI to be the main cause. Higher interest rates, the unwinding of 2020&ndash;22 hiring in technology and professional services, and firm relocations fall on the same industries.</li>
<li><strong>Exposure is not impact.</strong> The classification is one published measure. Other measures rank industries differently, and exposure is silent on whether AI replaces or augments the work.</li>
<li><strong>Classification uses recent CPS months.</strong> Industry scores use the occupational mix of the latest three CPS months, not the mix in 2022. If exposed industries have already shed exposed occupations, their scores are slightly understated. The grouping is recomputed monthly and could, in principle, move an industry across the threshold.</li>
<li><strong>Administrative reclassification.</strong> QCEW assigns each establishment one industry and one county. Recoding or a change in how a multi-site employer reports can move thousands of jobs in a single month. A step in Multnomah County in January 2024 has this appearance and has not been resolved.</li>
<li><strong>Suppression.</strong> The remainder rule recovers most withheld detail but assigns it a coarser exposure score, and fully withheld industries are missing. Results for small counties can depend on this treatment (see section 14, Umatilla County).</li>
<li><strong>Revisions.</strong> QCEW, CES and QWI are all revised. The page always uses the latest vintage, so history can change between monthly editions.</li>
<li><strong>Small numbers.</strong> In Crook and Umatilla counties the exposed group is a few hundred to about a thousand jobs. One employer can dominate.</li>
<li><strong>Private sector only</strong>, and jobs rather than hours, earnings, vacancies or unemployment.</li>
<li><strong>Short adoption record.</strong> Sector-level BTOS adoption has about a year of history.</li>
</ul>

<h2 id="s14">14. Independent check</h2>
<p>Before publication the headline figures were recomputed for three counties directly from the raw QCEW files by a separate, shorter calculation that omits the remainder rule (balanced four-digit cells only), and compared with a cruder cut that uses no exposure scores at all.</p>
<div class="tw"><table class="wide"><thead><tr><th>County</th><th>Page: AI-exposed change since Nov 2022</th><th>Recomputed without remainders</th><th>Comment</th></tr></thead><tbody>
<tr><td>Multnomah</td><td>&minus;10.6%</td><td>&minus;10.0%</td><td class="l">Agrees. Latest twelve months &minus;3.4% against &minus;3.9% the year before in both. As a cruder check, total employment in NAICS 51, 52, 54 and 55 fell 10.5% while all other private employment fell 1.9%.</td></tr>
<tr><td>Lane</td><td>&minus;10.2%</td><td>&minus;12.1%</td><td class="l">Same sign and order of magnitude; remainders soften the decline.</td></tr>
<tr><td>Umatilla</td><td>+30.8%</td><td>+10.4%</td><td class="l">Sensitive. Most of the page's increase comes from the "other information" remainder, where data-center employment is withheld at four-digit detail. The direction is robust; the size is not.</td></tr>
</tbody></table></div>
<p class="note">Check performed on the December 2026 edition (data through June 2026). It is repeated when the method changes, not every month.</p>

<h2 id="s15">15. Reproduction and references</h2>
<p>Every input is a public file from the agencies linked in section 1. The pipeline is a sequence of short scripts: download; build the panel; fetch CES; score exposure; classify and bridge; estimate, project and back-test; ages 22 to 24; map; adoption; page. Each month's estimates, projections and page data are archived so that later editions can be scored against them. Corrections are welcome.</p>
<ul>
<li>Brynjolfsson, E., Chandar, B., and Chen, R. (2025). "Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence." Stanford Digital Economy Lab.</li>
<li>Eloundou, T., Manning, S., Mishkin, P., and Rock, D. (2024). "GPTs are GPTs: Labor market impact potential of LLMs." <em>Science</em> 384.</li>
<li>Yale Budget Lab. Tracking the impact of AI on the labor market (continuing series).</li>
<li>Goldman Sachs Global Investment Research. "AI Adoption Tracker."</li>
<li>U.S. Bureau of Labor Statistics: QCEW; CES. U.S. Census Bureau: QWI; BTOS; CPS.</li>
</ul>

<footer><p>&copy; 2026 Conrad / Old i, LLC. Licensed under <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/" target="_blank" rel="license noopener">CC BY-NC-ND 4.0</a>. <a href="__JOBS__">Back to Job Trends</a>.</p>
<p><strong>Cite as:</strong> Johnson, N. A., et al. (2026). <em>Envision Portland Trends: Local job trends in the age of today's AI-driven economy. Methods, data and assumptions</em>. Conrad / Old i, LLC. https://envisionpdxtrends.com</p></footer>
</main></body></html>"""
rep = {'__CSS__': CSS, '__JOBS__': jobs_url, '__QL__': QL, '__CL__': CL, '__GEN__': M.get('generated', ''), '__BL__': B['latest'], '__CUT__': f"{M['cuts']['0.8']:.3f}",
       '__YRS__': f'{yrs:.1f}', '__AGE__': AGE, '__SECT__': SECT, '__DIAG__': DIAG, '__NMAP__': str(nmap), '__SCN__': str(sc['n']), '__SCB__': sg(sc['b'], 3), '__SCSE__': f"{sc['se']:.3f}",
       '__NOW__': f"{sc['now']:.0f}", '__MONTHS__': str(sc.get('months', 12))}
for k, v in rep.items(): HTML = HTML.replace(k, v)
open(out_path, 'w').write(HTML); print('wrote', out_path, len(HTML))

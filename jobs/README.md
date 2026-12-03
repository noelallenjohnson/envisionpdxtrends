# Job Trends

Source for the Job Trends side of envisionpdxtrends.com: how the nature of employment is shifting in ten Portland-area and Oregon counties, with Oregon and the United States for reference, seen through the published methods of the Stanford Digital Economy Lab, the Yale Budget Lab and the Goldman Sachs AI Adoption Tracker.

This folder lives on the `job-trends-preview` branch. The website (branch `gh-pages`) holds only the two built pages, at `jobs/index.html` and `jobs/audit.html`, first published 2 December 2026.

## Publishing an approved month to the website

Only after Noel has approved that month's preview. From this folder, with `data/` present, build the two live copies (their links differ from the copies kept here) and commit just those two files to `gh-pages`:

    python3 pipeline/08_build_page.py data/jobs_data.json site_css.txt <gh-pages checkout>/jobs/index.html ../ audit.html
    python3 pipeline/08b_build_audit.py data/jobs_data.json site_css.txt <gh-pages checkout>/jobs/audit.html ./

Do not change anything else on `gh-pages`. The Housing Trends | Job Trends toggle on the housing page lives in `pipeline/build_site.py` on that branch.

| Path | What it is |
|---|---|
| `jobs.html` | The page. One self-contained file, rebuilt each month. Do not edit by hand. |
| `pipeline/08_build_page.py` | The page template. All of the page's wording lives here. |
| `audit.html`, `pipeline/08b_build_audit.py` | The audit page for economists: methods, data sources, assumptions, diagnostics by place and known limitations. Rebuilt each month with the page. |
| `pipeline/areas.py` | The list of counties shown. Add or remove a county here. |
| `pipeline/01` to `07` | Download public data, classify industries by AI exposure, estimate current months, project, build the ages 22 to 24 view, and gather business AI adoption. |
| `pipeline/06c_map.py`, `oregon_counties.json` | The statewide map layer and simplified county outlines (rebuilt only if counties change, with `tools_make_geometry.py`). |
| `pipeline/09_save_history.py` | Saves each month's estimates and projections. |
| `history/` | One file per month: what the page estimated and projected, kept so later months can be scored against measured data. |
| `run.sh` | Runs the whole monthly refresh in order. |

## The monthly refresh

`sh run.sh` from this folder. It needs Python with pandas, numpy and openpyxl, and about 2 GB of disk for downloads (the `data/` folder, which is not kept in the repository).

The payroll survey step (`03_ces.py`) uses the Bureau of Labor Statistics API. Without a registration key the API refuses most requests from shared addresses, so the step retries for several minutes. A free key from https://data.bls.gov/registrationEngine/ set as `BLS_API_KEY` makes it reliable.

## What is measured, estimated and projected

- **Measured:** private-sector jobs by four-digit industry from the BLS Quarterly Census of Employment and Wages. Figures are by county; Portland is seen through Multnomah County. Only industries published for every month since 2022 are used at four-digit detail; jobs whose detail is withheld are counted at the three-digit or sector level as "other" rows, so suppressed employers (for example data centers in small counties) are still included where the coarser total is published.
- **Ages 22 to 24:** Census Quarterly Workforce Indicators bulk files, three-digit industries, by county. Measured only.
- **Current estimate:** months after the last measured quarter. Monthly payroll survey growth by sector (Portland metro for the four Portland-area counties, Oregon for the others) is applied to the county's industry mix, then adjusted by a share of the recent gap between that calculation and the measured figures. The share is chosen each month by testing against the past.
- **Projection:** 24 months ahead on the relative index. A straight and a curved trend are both tested against the past each month; the one that tests better sets the projection, and the size of its past misses sets the range.

## Exposure scores

Occupation scores are from Eloundou, Manning, Mishkin and Rock, "GPTs are GPTs" (Science, 2024). Each industry's score is the average for the people who work in it, from the three most recent Current Population Survey monthly files. The most-exposed fifth of industries, by national jobs in the year ending November 2022, is the group the page tracks.

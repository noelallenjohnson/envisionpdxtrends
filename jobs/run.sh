#!/bin/sh
# Monthly refresh of the Job Trends page. Run from this folder: sh run.sh
set -e
python3 pipeline/01_download.py
python3 pipeline/02_panel.py
python3 pipeline/03_ces.py
python3 pipeline/04_exposure.py
python3 pipeline/04b_examples.py
python3 pipeline/05_analyze.py
python3 pipeline/06_estimates.py
python3 pipeline/06b_age.py
python3 pipeline/06c_map.py
python3 pipeline/07_adoption.py
python3 pipeline/08_build_page.py data/jobs_data.json site_css.txt jobs.html ../index.html audit.html
python3 pipeline/08b_build_audit.py data/jobs_data.json site_css.txt audit.html jobs.html
python3 pipeline/09_save_history.py

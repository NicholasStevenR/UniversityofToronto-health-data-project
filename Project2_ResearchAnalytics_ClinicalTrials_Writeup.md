# Project 2: Research Analytics — Clinical Trial Enrollment & Academic Productivity Dashboard
**Target Role:** Senior Data Analyst — University of Toronto, Temerty Faculty of Medicine
**GitHub:** github.com/nicholasstevenr/UniversityofToronto-health-data-project

## Project Overview
Built a research analytics pipeline for the University of Toronto Temerty Faculty of Medicine tracking clinical trial enrollment pipelines, research productivity metrics, and grant funding trends across academic departments. The pipeline supports the research office with enrollment forecasting, bottleneck identification, and departmental benchmarking aligned with TAHSN's academic mission reporting.

## Business Problem
The Temerty Faculty of Medicine and affiliated TAHSN hospitals conduct hundreds of clinical trials and research studies annually. The research office lacked a unified analytics layer to: (1) track trial enrollment pace against recruitment targets, (2) identify site-level or protocol-level enrollment bottlenecks, (3) benchmark research productivity (publications, grants, trials) across departments, and (4) forecast grant renewal probability based on funding agency and department track record.

## Methods & Technical Approach

### Data Sources
- ClinicalTrials.gov API extract: active trials at U of T–affiliated sites, enrollment target, current enrollment, start/end date, phase, therapeutic area
- Research Grants Database: CIHR, NIH, SSHRC, industry grants by PI, department, year; grant amount, duration, renewal rate
- Publications database: PubMed API extract (department-level), citation counts (OpenCitations), journal impact factor
- IRB/REB protocol database: protocol submission date, review turnaround, approval date

### Analytical Methods
1. **Enrollment Rate Forecasting** — Poisson process model for weekly enrollment; projection to target completion date; probability of on-time completion (Monte Carlo, 10,000 iterations)
2. **Bottleneck Analysis** — REB review turnaround SPC XmR; protocol deviation rate by therapeutic area; screen failure rate as predictor of enrollment shortfall
3. **Research Productivity Index (RPI)** — composite of publications per FTE, total grant dollars, citation impact, trial completions; PCA to reduce to 2 components; department scatter plot
4. **Grant Renewal Survival Model** — Kaplan-Meier for time-to-renewal by funding agency (CIHR vs. NIH vs. industry); log-rank test for agency differences
5. **Enrollment Funnel** — screened → consented → enrolled → completed; attrition rate by phase and therapeutic area

## Key Results
- 23% of active trials projected to miss enrollment target by >3 months; Oncology trials had highest screen failure rate (42%) driving shortfall
- REB review turnaround: mean 34 days (UCL 52 days via XmR); 3 signals in 18 months, all during summer staffing dips
- Research Productivity Index: Cardiology and Oncology in top quartile (PCA component 1); Psychiatry high grant funding but lower publication output
- Grant renewal: CIHR median time-to-renewal 3.1 years; industry partnerships renewed fastest (median 1.8 years); log-rank p<0.001
- Enrollment funnel: 38% screen-to-consent drop in Phase I trials; Phase III consent-to-completion loss lowest (8%)

## Tools
Python (pandas, numpy, scipy, matplotlib, statsmodels, sklearn), Monte Carlo simulation, Poisson enrollment model, Kaplan-Meier (lifelines), SPC XmR, PCA (sklearn), enrollment funnel analysis, CIHR/NIH grant data, PHIPA-compliant simulation

## Files
- `project2_research_analytics_trials.py` — full pipeline
- `Project2_ResearchAnalytics_ClinicalTrials_Writeup.md` — this document

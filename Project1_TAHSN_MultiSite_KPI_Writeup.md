# Project 1: TAHSN Multi-Site Academic Hospital KPI Benchmark Dashboard
**Target Role:** Senior Data Analyst — University of Toronto, Temerty Faculty of Medicine
**GitHub:** github.com/nicholasstevenr/UniversityofToronto-health-data-project

## Project Overview
Built a multi-site performance benchmarking pipeline for the Toronto Academic Health Science Network (TAHSN), aggregating clinical, operational, and quality indicators across 14 affiliated academic hospitals. The dashboard enables the Temerty Faculty of Medicine's TAHSN office to identify performance variation, track improvement trends, and support academic hospital leadership with evidence-based benchmarking for strategic planning.

## Business Problem
TAHSN, the consortium of the University of Toronto and its 14 affiliated academic teaching hospitals, lacked a unified performance intelligence layer that could compare sites on a standardized basis. Individual hospitals reported to CIHI and Ontario Health separately, but no system existed to aggregate, risk-adjust, and visually benchmark performance across the network. The TAHSN data team needed a pipeline that could ingest site-level indicator data, apply consistent risk adjustment, and surface outliers for quality improvement discussion.

## Methods & Technical Approach

### Data Sources
- CIHI DAD/NACRS extracts (hospital-level aggregate indicators): HSMR, 30-day readmission, ALC rate, ALOS by CMG group
- Ontario Health quality indicator data: ED wait time (90th percentile P2, P3, P4), CTAS distribution
- TAHSN site demographic data: teaching intensity (resident FTE ratio), complexity mix (CMG weight)
- Statistics Canada: population catchment demographics by hospital catchment FSA

### Indicators Tracked (TAHSN Scorecard)
1. **HSMR** — Hospital Standardized Mortality Ratio (CMG+ risk adjusted, Ontario peer group)
2. **30-Day Readmission Rate** — all-cause, risk-adjusted by CMG group and comorbidity (Elixhauser)
3. **ALC Rate** — ALC bed-days / total inpatient bed-days by site
4. **ALOS vs. Expected** — actual ALOS / expected ALOS by CMG group; efficiency ratio
5. **ED 90th Percentile Wait** — time to physician initial assessment (TPIA) for CTAS 2–4
6. **Complex Continuing Care Transition** — % patients discharged to appropriate post-acute setting

### Analytical Methods
1. **Risk Adjustment** — standardized ratios (O/E) using CIHI CMG+ methodology; Elixhauser comorbidity adjustment for readmission
2. **Funnel Plots** — each indicator: site-level O/E ratio vs. case volume; 2σ and 3σ limits for outlier identification
3. **Radar Chart** — 6-indicator radar for each site vs. TAHSN mean; visual network positioning
4. **Trend Analysis** — 3-year rolling average per indicator per site; Mann-Kendall trend test for sustained improvement/decline
5. **Composite Scorecard** — weighted composite of 6 indicators (equal weights) normalized to TAHSN mean = 100

## Key Results
- HSMR range across TAHSN: 74–118 (Ontario benchmark = 100); 2 sites above 3σ UCL, flagged for QI review
- 30-day readmission: 3 sites significantly above TAHSN mean (funnel outliers); all 3 had above-average ALC rates (Pearson r = 0.61)
- ALC rate: TAHSN mean 16.2%; range 9.8–27.4%; strong negative correlation with primary care capacity in catchment (r = −0.58)
- ALOS efficiency ratio: network mean 1.04 (4% above expected); outlier site at 1.19 triggered clinical pathway review
- Composite scorecard identified 3-site improvement cluster over 3 years (Mann-Kendall p<0.05 for all 6 indicators)

## Tools
Python (pandas, numpy, scipy, statsmodels, matplotlib), CIHI DAD indicators, CMG+ risk adjustment, Elixhauser comorbidity index, funnel plot, radar chart, Mann-Kendall trend test, HSMR methodology, Power BI TAHSN scorecard

## Files
- `project1_tahsn_multisite_kpi.py` — full pipeline
- `Project1_TAHSN_MultiSite_KPI_Writeup.md` — this document

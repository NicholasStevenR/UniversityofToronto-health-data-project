"""
TAHSN Multi-Site Academic Hospital KPI Benchmark Dashboard
Author: Nicholas Steven
Target Role: Senior Data Analyst — University of Toronto, Temerty Faculty of Medicine
Repo: github.com/nicholasstevenr/UniversityofToronto-health-data-project

Aggregates HSMR, readmission, ALC, ALOS, ED waits across 14 TAHSN sites.
Funnel plots, radar charts, Mann-Kendall trend, composite scorecard.
"""

import pandas as pd
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings("ignore")

TAHSN_SITES = [
    "Toronto General","Toronto Western","Mount Sinai","SickKids",
    "St. Michaels","Unity Health - St. Joseph","Sunnybrook","CAMH",
    "Baycrest","UHN - Princess Margaret","Holland Bloorview",
    "Bridgepoint Sinai","West Park","Toronto Rehab UHN"
]
np.random.seed(42)


# ── 1. Simulate TAHSN Site-Level Indicator Data ────────────────────────────────

def simulate_tahsn_indicators(n_years: int = 3, seed: int = 42) -> pd.DataFrame:
    """Simulate 3-year TAHSN scorecard data for 14 sites."""
    rng     = np.random.default_rng(seed)
    records = []
    for yr in range(2022, 2022 + n_years):
        for site in TAHSN_SITES:
            # Each site has a latent "quality" factor
            q = rng.normal(0, 0.15)
            hsmr        = rng.normal(100 - q*40, 8).round(1)
            readmit_oe  = rng.normal(1.0 - q*0.25, 0.08).round(3)
            alc_rate    = rng.normal(16.2 + q*15, 2.5).clip(5, 35).round(1)
            alos_eff    = rng.normal(1.04 + q*0.15, 0.06).clip(0.80, 1.30).round(3)
            ed_wait_90  = rng.normal(280 - q*60, 35).clip(120, 480).round(0)
            volume      = rng.integers(8000, 28000)
            records.append({
                "year": yr, "site": site,
                "hsmr": hsmr, "readmit_oe": readmit_oe,
                "alc_rate": alc_rate, "alos_eff": alos_eff,
                "ed_wait_90_min": ed_wait_90, "volume": volume,
            })
    df = pd.DataFrame(records)
    print(f"\n── TAHSN Indicator Summary (latest year) ──")
    latest = df[df["year"] == df["year"].max()]
    for col in ["hsmr","readmit_oe","alc_rate","alos_eff"]:
        print(f"  {col}: mean={latest[col].mean():.2f}, "
              f"range=[{latest[col].min():.2f}–{latest[col].max():.2f}]")
    return df


# ── 2. Funnel Plot Data ────────────────────────────────────────────────────────

def funnel_plot_hsmr(df: pd.DataFrame, year: int = 2024) -> pd.DataFrame:
    """HSMR funnel plot: site O/E vs. volume with 2σ/3σ limits."""
    latest = df[df["year"] == year].copy()
    mu     = latest["hsmr"].mean()
    sigma  = latest["hsmr"].std()
    v      = latest["volume"]
    latest["funnel_ucl3"] = mu + 3 * sigma / np.sqrt(v / v.mean())
    latest["funnel_lcl3"] = mu - 3 * sigma / np.sqrt(v / v.mean())
    latest["funnel_ucl2"] = mu + 2 * sigma / np.sqrt(v / v.mean())
    latest["outlier3"]    = (latest["hsmr"] > latest["funnel_ucl3"]) | \
                             (latest["hsmr"] < latest["funnel_lcl3"])
    print(f"\n── HSMR Funnel Plot ({year}) ──")
    print(f"  TAHSN mean HSMR: {mu:.1f}")
    print(f"  3σ outliers: {latest['outlier3'].sum()} sites")
    return latest[["site","hsmr","volume","funnel_ucl3","funnel_lcl3","outlier3"]]


# ── 3. Composite Scorecard ────────────────────────────────────────────────────

def composite_scorecard(df: pd.DataFrame, year: int = 2024) -> pd.DataFrame:
    """Normalize 6 indicators to TAHSN mean = 100; compute composite."""
    latest = df[df["year"] == year].copy()
    # For HSMR, readmit_oe, alc_rate, alos_eff, ed_wait_90: lower is better
    # Invert: score = 200 - (value / mean * 100) so mean site = 100
    for col, lower_is_better in [("hsmr", True), ("readmit_oe", True),
                                   ("alc_rate", True), ("alos_eff", True),
                                   ("ed_wait_90_min", True)]:
        mn = latest[col].mean()
        if lower_is_better:
            latest[f"{col}_score"] = 200 - (latest[col] / mn * 100)
        else:
            latest[f"{col}_score"] = latest[col] / mn * 100

    score_cols = [c for c in latest.columns if c.endswith("_score")]
    latest["composite_score"] = latest[score_cols].mean(axis=1)
    ranked = latest[["site","composite_score"] + score_cols].sort_values(
        "composite_score", ascending=False)
    print(f"\n── TAHSN Composite Scorecard ({year}) ──")
    print(ranked[["site","composite_score"]].round(1).to_string(index=False))
    return ranked


# ── 4. Mann-Kendall Trend Test ────────────────────────────────────────────────

def mann_kendall_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Mann-Kendall trend test for HSMR over 3 years per site."""
    records = []
    for site in TAHSN_SITES:
        sub = df[df["site"] == site].sort_values("year")
        x   = sub["hsmr"].values
        n   = len(x)
        s   = sum(np.sign(x[j] - x[i]) for i in range(n) for j in range(i+1, n))
        var_s = n * (n-1) * (2*n+5) / 18
        z     = (s - np.sign(s)) / np.sqrt(var_s) if var_s > 0 else 0
        p     = 2 * (1 - stats.norm.cdf(abs(z)))
        records.append({
            "site": site, "mk_s": s, "mk_z": round(z, 2), "p": round(p, 3),
            "trend": "Improving" if s < 0 and p < 0.10 else
                     "Worsening" if s > 0 and p < 0.10 else "Stable"
        })
    result = pd.DataFrame(records)
    print("\n── Mann-Kendall HSMR Trend (3-year) ──")
    print(result[["site","mk_z","p","trend"]].to_string(index=False))
    return result


# ── Demo ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    df      = simulate_tahsn_indicators()
    funnel  = funnel_plot_hsmr(df)
    scored  = composite_scorecard(df)
    trends  = mann_kendall_trends(df)

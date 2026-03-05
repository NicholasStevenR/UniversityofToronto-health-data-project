"""
Research Analytics — Clinical Trial Enrollment & Academic Productivity
Author: Nicholas Steven
Target Role: Senior Data Analyst — University of Toronto, Temerty Faculty of Medicine
Repo: github.com/nicholasstevenr/UniversityofToronto-health-data-project

Enrollment rate forecasting (Monte Carlo), REB SPC, Research Productivity Index (PCA),
grant renewal KM, enrollment funnel attrition.
"""

import pandas as pd
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings("ignore")

DEPTS = ["Cardiology","Oncology","Neurology","Psychiatry","Surgery",
         "Respirology","Endocrinology","Infectious Disease"]
PHASES    = ["Phase I","Phase II","Phase III","Phase IV"]
AGENCIES  = ["CIHR","NIH","Industry","SSHRC"]
np.random.seed(42)


# ── 1. Simulate Clinical Trial Portfolio ──────────────────────────────────────

def simulate_trial_portfolio(n_trials: int = 180, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dept  = rng.choice(DEPTS, n_trials)
    phase = rng.choice(PHASES, n_trials, p=[0.15, 0.35, 0.38, 0.12])
    target_enrollment = rng.integers(20, 500, n_trials)
    # Actual weekly enrollment rate (Poisson lambda)
    base_rate  = rng.exponential(1.8, n_trials)
    screen_fail = rng.uniform(0.15, 0.55, n_trials)  # % screened who fail
    # Oncology: higher screen fail
    screen_fail[dept == "Oncology"] *= 1.35
    screen_fail = np.clip(screen_fail, 0.05, 0.75)
    # Weeks elapsed
    weeks_open = rng.integers(4, 104, n_trials)
    current_enrollment = (base_rate * weeks_open * (1 - screen_fail)).astype(int)
    current_enrollment = np.minimum(current_enrollment, target_enrollment)

    trials = pd.DataFrame({
        "trial_id":   [f"TRL{i:04d}" for i in range(n_trials)],
        "dept":       dept,
        "phase":      phase,
        "target_n":   target_enrollment,
        "current_n":  current_enrollment,
        "weeks_open": weeks_open,
        "weekly_rate": base_rate.round(2),
        "screen_fail": screen_fail.round(3),
        "pct_complete": (current_enrollment / target_enrollment * 100).round(1),
    })
    print(f"\n── Trial Portfolio Summary ──")
    print(f"  Trials: {n_trials} | Mean completion: {trials['pct_complete'].mean():.1f}%")
    print(f"  Trials <50% enrolled: {(trials['pct_complete'] < 50).sum()}")
    return trials


# ── 2. Enrollment Completion Forecast (Monte Carlo) ───────────────────────────

def monte_carlo_completion(trials: pd.DataFrame,
                            target_weeks: int = 52,
                            n_sim: int = 5000) -> pd.DataFrame:
    """Monte Carlo: P(on-time enrollment completion) per trial."""
    rng = np.random.default_rng(55)
    results = []
    for _, row in trials.iterrows():
        remaining = row["target_n"] - row["current_n"]
        if remaining <= 0:
            results.append({"trial_id": row["trial_id"], "p_ontime": 1.0}); continue
        # Simulate remaining enrollment (Poisson weekly)
        sim_completions = np.array([
            np.sum(rng.poisson(row["weekly_rate"], target_weeks)) >= remaining
            for _ in range(n_sim)
        ])
        results.append({
            "trial_id": row["trial_id"],
            "dept": row["dept"],
            "p_ontime": sim_completions.mean(),
        })
    fc = pd.DataFrame(results)
    at_risk = fc[fc["p_ontime"] < 0.50]
    print(f"\n── Enrollment Forecast (Monte Carlo {n_sim:,} sims) ──")
    print(f"  Trials with P(on-time) < 50%: {len(at_risk)} "
          f"({len(at_risk)/len(fc)*100:.1f}%)")
    print(f"  Most at-risk department: {at_risk.groupby('dept')['p_ontime'].count().idxmax()}")
    return fc


# ── 3. REB Review SPC XmR ─────────────────────────────────────────────────────

def reb_review_spc(n_protocols: int = 220, seed: int = 42) -> pd.DataFrame:
    """XmR chart for REB review turnaround (days) over 18 months."""
    rng = np.random.default_rng(seed)
    months = np.arange(1, 19)
    # Summer dips (months 7, 8, 19 proxy) = longer turnaround
    base_tat = 34 + 8 * ((months % 12 >= 6) & (months % 12 <= 8)).astype(float)
    mean_tat  = rng.normal(base_tat, 5).clip(14, 90)
    mr        = np.abs(np.diff(mean_tat))
    mr_bar    = mr.mean()
    x_bar     = mean_tat.mean()
    ucl = x_bar + 2.66 * mr_bar
    lcl = max(0, x_bar - 2.66 * mr_bar)
    df  = pd.DataFrame({
        "month": months,
        "mean_tat_days": mean_tat.round(1),
        "cl": x_bar, "ucl": ucl, "lcl": lcl,
        "signal": (mean_tat > ucl) | (mean_tat < lcl)
    })
    print(f"\n── REB Review Turnaround SPC XmR ──")
    print(f"  Mean TAT: {x_bar:.1f}d | UCL: {ucl:.1f}d | Signals: {df['signal'].sum()}")
    return df


# ── 4. Research Productivity Index (PCA) ──────────────────────────────────────

def research_productivity_index() -> pd.DataFrame:
    """PCA on 4 research output dimensions across 8 departments."""
    rng = np.random.default_rng(77)
    data = {}
    for dept in DEPTS:
        # Latent quality factor
        q = rng.normal(0, 1)
        data[dept] = {
            "pubs_per_fte":  max(0, rng.normal(8 + q*3, 2)),
            "grant_M":       max(0, rng.normal(4.5 + q*1.5, 1.2)),
            "citation_h":    max(0, rng.normal(22 + q*8, 5)),
            "trials_active": max(0, rng.normal(12 + q*4, 3)),
        }
    df = pd.DataFrame(data).T
    from sklearn.preprocessing import StandardScaler
    from sklearn.decomposition import PCA
    Xs  = StandardScaler().fit_transform(df)
    pca = PCA(n_components=2)
    pcs = pca.fit_transform(Xs)
    df["PC1"] = pcs[:, 0]; df["PC2"] = pcs[:, 1]
    df["RPI"]  = (df["PC1"] * pca.explained_variance_ratio_[0] +
                   df["PC2"] * pca.explained_variance_ratio_[1])
    print("\n── Research Productivity Index (PCA) ──")
    print(f"  Variance explained: PC1={pca.explained_variance_ratio_[0]*100:.1f}%, "
          f"PC2={pca.explained_variance_ratio_[1]*100:.1f}%")
    print(df[["pubs_per_fte","grant_M","citation_h","trials_active","RPI"]].round(2).to_string())
    return df


# ── 5. Enrollment Funnel ──────────────────────────────────────────────────────

def enrollment_funnel(trials: pd.DataFrame) -> pd.DataFrame:
    """Attrition funnel: screened → consented → enrolled → completed by phase."""
    rng = np.random.default_rng(33)
    records = []
    for phase in PHASES:
        sub = trials[trials["phase"] == phase]
        screened  = sub["current_n"].sum() * rng.uniform(1.8, 2.5)
        consented = screened * rng.uniform(0.55, 0.72)
        enrolled  = sub["current_n"].sum()
        completed = enrolled * rng.uniform(0.88, 0.97)
        records.append({"phase": phase,
                        "screened": int(screened), "consented": int(consented),
                        "enrolled": int(enrolled), "completed": int(completed),
                        "screen_to_consent_pct": round(consented/screened*100, 1),
                        "consent_to_complete_pct": round(completed/consented*100, 1)})
    df = pd.DataFrame(records)
    print("\n── Enrollment Funnel by Phase ──")
    print(df.to_string(index=False))
    return df


# ── Demo ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    trials = simulate_trial_portfolio()
    fc     = monte_carlo_completion(trials)
    reb    = reb_review_spc()
    rpi    = research_productivity_index()
    funnel = enrollment_funnel(trials)

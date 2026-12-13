"""
Stage 4: A/B Test Power Planning & Experimental Log Analyzer.

Usage:
  1) Generate Sample Size & Power Table:
       python src/ab_test_power_and_analysis.py
  2) Analyze Real Experiment CSV exported from Google Sheets:
       python src/ab_test_power_and_analysis.py --csv data/ab_logs.csv
"""

import argparse
import math
import os
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize, proportions_ztest, proportion_confint
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
TABLE_DIR = os.path.join(BASE_DIR, "outputs", "tables")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(TABLE_DIR, exist_ok=True)

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False


def build_power_plan() -> pd.DataFrame:
    pwr = NormalIndPower()
    specs = [
        (0.15, 0.30, 0.80, 0.05),
        (0.15, 0.35, 0.80, 0.05),
        (0.20, 0.38, 0.80, 0.05),
        (0.20, 0.40, 0.80, 0.05),
        (0.25, 0.45, 0.80, 0.05),
    ]
    rows = []
    for p1, p2, power, alpha in specs:
        es = proportion_effectsize(p2, p1)
        n_group = math.ceil(pwr.solve_power(effect_size=es, power=power, alpha=alpha, ratio=1.0, alternative="two-sided"))
        rows.append({
            "baseline_ctr_A": f"{p1:.0%}",
            "target_ctr_B": f"{p2:.0%}",
            "mde_pct_point": f"+{(p2 - p1) * 100:.0f}%p",
            "alpha": alpha,
            "power": power,
            "n_per_group": n_group,
            "total_sample_needed": n_group * 2,
        })
    plan_df = pd.DataFrame(rows)
    out_path = os.path.join(TABLE_DIR, "ab_test_power_plan.csv")
    plan_df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print("[Power Plan Saved]", out_path)
    print(plan_df.to_string(index=False))
    return plan_df


def analyze_logs(csv_path: str) -> None:
    df = pd.read_csv(csv_path)
    df = df[df["variant"].isin(["A", "B"])].drop_duplicates(subset=["session_id"]).copy()
    df["clicked"] = pd.to_numeric(df["clicked"], errors="coerce").fillna(0).astype(int)
    df["autonomy_score"] = pd.to_numeric(df["autonomy_score"], errors="coerce")

    n_a = int((df["variant"] == "A").sum())
    n_b = int((df["variant"] == "B").sum())
    c_a = int(df.loc[df["variant"] == "A", "clicked"].sum())
    c_b = int(df.loc[df["variant"] == "B", "clicked"].sum())

    if n_a == 0 or n_b == 0:
        raise ValueError("A/B 그룹 중 표본이 0명인 그룹이 있어 검정을 진행할 수 없습니다.")

    # 1. Sample Ratio Mismatch (SRM) Check
    _, p_srm = stats.chisquare([n_a, n_b], f_exp=[(n_a + n_b) / 2, (n_a + n_b) / 2])

    # 2. CTR Two-Proportion Z-test & Fisher's Exact Test
    ctr_a = c_a / n_a
    ctr_b = c_b / n_b
    ci_a = proportion_confint(c_a, n_a, alpha=0.05, method="wilson")
    ci_b = proportion_confint(c_b, n_b, alpha=0.05, method="wilson")
    z_stat, p_ctr_z = proportions_ztest([c_b, c_a], [n_b, n_a], alternative="two-sided")
    _, p_ctr_fisher = stats.fisher_exact([[c_b, n_b - c_b], [c_a, n_a - c_a]])

    abs_lift = ctr_b - ctr_a
    rel_lift = (ctr_b - ctr_a) / ctr_a if ctr_a > 0 else np.nan

    print("\n=== A/B TEST RESULTS ===")
    print(f"SRM Check (50:50): N_A={n_a}, N_B={n_b}, p_SRM={p_srm:.4f} ({'OK' if p_srm >= 0.01 else 'WARNING: SRM'})")
    print(f"CTR A (Control)  : {c_a}/{n_a} = {ctr_a:.2%} (95% CI: {ci_a[0]:.2%} ~ {ci_a[1]:.2%})")
    print(f"CTR B (Treatment): {c_b}/{n_b} = {ctr_b:.2%} (95% CI: {ci_b[0]:.2%} ~ {ci_b[1]:.2%})")
    print(f"Lift             : {abs_lift:+.2%}p (Relative: {rel_lift:+.1%})")
    print(f"CTR Significance : Z={z_stat:.3f}, p_Z={p_ctr_z:.4e}, p_Fisher={p_ctr_fisher:.4e}")

    # 3. 1-7 Autonomy Score Analysis (among respondents)
    sc_a = df.loc[(df["variant"] == "A") & df["autonomy_score"].notna(), "autonomy_score"]
    sc_b = df.loc[(df["variant"] == "B") & df["autonomy_score"].notna(), "autonomy_score"]
    has_scores = len(sc_a) >= 2 and len(sc_b) >= 2
    if has_scores:
        t_stat, p_t = stats.ttest_ind(sc_b, sc_a, equal_var=False)
        u_stat, p_u = stats.mannwhitneyu(sc_b, sc_a, alternative="two-sided")
        print(f"\nAutonomy Score A (n={len(sc_a)}): mean={sc_a.mean():.2f}, sd={sc_a.std(ddof=1):.2f}, median={sc_a.median():.1f}")
        print(f"Autonomy Score B (n={len(sc_b)}): mean={sc_b.mean():.2f}, sd={sc_b.std(ddof=1):.2f}, median={sc_b.median():.1f}")
        print(f"Score Significance: Welch t={t_stat:.3f} (p={p_t:.4e}), Mann-Whitney U={u_stat:.1f} (p={p_u:.4e})")

    # Save summary table & chart
    summary = pd.DataFrame([
        {"variant": "A (통제군)", "impressions": n_a, "clicks": c_a, "ctr": ctr_a,
         "ci_low": ci_a[0], "ci_high": ci_a[1],
         "rating_n": len(sc_a), "rating_mean": sc_a.mean() if len(sc_a) else np.nan},
        {"variant": "B (실험군)", "impressions": n_b, "clicks": c_b, "ctr": ctr_b,
         "ci_low": ci_b[0], "ci_high": ci_b[1],
         "rating_n": len(sc_b), "rating_mean": sc_b.mean() if len(sc_b) else np.nan},
    ])
    summary.to_csv(os.path.join(TABLE_DIR, "ab_test_results_summary.csv"), index=False, encoding="utf-8-sig")

    fig, axes = plt.subplots(1, 2 if has_scores else 1, figsize=(12.5 if has_scores else 6.5, 5.2))
    ax1 = axes[0] if has_scores else axes
    ctrs = [ctr_a * 100, ctr_b * 100]
    yerrs = [
        [(ctr_a - ci_a[0]) * 100, (ctr_b - ci_b[0]) * 100],
        [(ci_a[1] - ctr_a) * 100, (ci_b[1] - ctr_b) * 100],
    ]
    bars = ax1.bar(["A안 (통제군)", "B안 (실험군)"], ctrs, yerr=yerrs, capsize=7,
                   color=["#64748B", "#2563EB"], width=0.52)
    for b, val, n_tot, c_tot in zip(bars, ctrs, [n_a, n_b], [c_a, c_b]):
        ax1.text(b.get_x() + b.get_width() / 2, val + 3.5, f"{val:.1f}%\n({c_tot}/{n_tot})",
                 ha="center", fontsize=10, fontweight="bold")
    ax1.set_ylim(0, max(ctrs) + 22)
    ax1.set_ylabel("클릭률 CTR (%)", fontsize=10.5)
    ax1.set_title(f"CTR 비교 (Z={z_stat:.2f}, p={p_ctr_z:.4f})", fontsize=12, fontweight="bold")
    ax1.grid(axis="y", alpha=0.25)

    if has_scores:
        ax2 = axes[1]
        means = [sc_a.mean(), sc_b.mean()]
        sds = [sc_a.std(ddof=1), sc_b.std(ddof=1)]
        bars2 = ax2.bar(["A안 (통제군)", "B안 (실험군)"], means, yerr=sds, capsize=7,
                        color=["#64748B", "#0D9488"], width=0.52)
        for b, m, n_r in zip(bars2, means, [len(sc_a), len(sc_b)]):
            ax2.text(b.get_x() + b.get_width() / 2, m + 0.35, f"{m:.2f}점\n(n={n_r})",
                     ha="center", fontsize=10, fontweight="bold")
        ax2.set_ylim(1, 7.8)
        ax2.set_ylabel("주체적 선택 도움 점수 (1~7점)", fontsize=10.5)
        ax2.set_title(f"자기주도 선택 도움도 (p={p_u:.4f})", fontsize=12, fontweight="bold")
        ax2.grid(axis="y", alpha=0.25)

    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig5_ab_test_results.png"), bbox_inches="tight", dpi=220)
    plt.close(fig)
    print("[Saved Figure]", os.path.join(FIG_DIR, "fig5_ab_test_results.png"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=str, default=None, help="Path to exported Google Sheets CSV")
    args = parser.parse_args()

    build_power_plan()
    if args.csv:
        analyze_logs(args.csv)

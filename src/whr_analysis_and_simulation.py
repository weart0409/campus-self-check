"""
World Happiness Report (2019-2025) Decomposition Analysis,
Predictive Modeling (Track A & Track B), and South Korea What-If Simulation.
"""

import os
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
from sklearn.model_selection import KFold, GroupKFold, cross_validate
from sklearn.linear_model import LinearRegression, RidgeCV
from sklearn.ensemble import RandomForestRegressor
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# ---------------------------------------------------------
# 0. Setup paths and Korean font styling
# ---------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "World_Happiness_Report_2019_to_2025_Decomposition.csv")
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
TABLE_DIR = os.path.join(BASE_DIR, "outputs", "tables")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(TABLE_DIR, exist_ok=True)

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 180
plt.rcParams["savefig.dpi"] = 220

FACTORS6 = [
    "log_gdp_per_capita",
    "social_support",
    "healthy_life_expectancy",
    "freedom_to_make_life_choices",
    "generosity",
    "perceptions_of_corruption",
]
FACTOR_LABELS_KR = {
    "log_gdp_per_capita": "1인당 GDP (log)",
    "social_support": "사회적 지지",
    "healthy_life_expectancy": "건강수명",
    "freedom_to_make_life_choices": "삶의 선택 자유",
    "generosity": "관용(기부)",
    "perceptions_of_corruption": "부패 인식(청렴도)",
}
TARGET = "life_evaluation_(3-year_average)"

# ---------------------------------------------------------
# 1. Load and Clean Data (Rules 1 & 2)
# ---------------------------------------------------------
raw = pd.read_csv(DATA_PATH)
df = raw.dropna().copy().reset_index(drop=True)  # Drops 9 rows with missing values -> N=1,013
df25 = df[df["year"] == 2025].copy().reset_index(drop=True)  # N=145
df25["clean_rank"] = df25[TARGET].rank(ascending=False, method="min").astype(int)

print(f"[Data] Raw={len(raw)}, Clean={len(df)} (dropped {len(raw)-len(df)} rows), 2025 Clean={len(df25)}")

# ---------------------------------------------------------
# 2. Deep Statistical Diagnostics (2025 & High-GDP Paradox)
# ---------------------------------------------------------
groups_cont = [g[TARGET].values for _, g in df25.groupby("continent")]
f_cont, p_cont = stats.f_oneway(*groups_cont)
h_cont, p_kw_cont = stats.kruskal(*groups_cont)

gdp_q75 = df25["log_gdp_per_capita"].quantile(0.75)
high_gdp = df25[df25["log_gdp_per_capita"] >= gdp_q75].copy()
low_gdp = df25[df25["log_gdp_per_capita"] < gdp_q75].copy()

print(f"[Continent ANOVA 2025] F={f_cont:.4f} (p={p_cont:.2e}), Kruskal H={h_cont:.4f} (p={p_kw_cont:.2e})")
print(f"[High-GDP Q75 >= {gdp_q75:.3f}, N={len(high_gdp)}]")
for f in FACTORS6:
    r_hi, p_hi = stats.pearsonr(high_gdp[TARGET], high_gdp[f])
    r_all, p_all = stats.pearsonr(df25[TARGET], df25[f])
    print(f"  {f:30s} | All25 r={r_all:+.3f} (p={p_all:.2e}) | High-GDP r={r_hi:+.3f} (p={p_hi:.2e})")

# ---------------------------------------------------------
# 3. Track A: 2019-2025 Full Panel (N=1,013)
# ---------------------------------------------------------
cv5 = KFold(n_splits=5, shuffle=True, random_state=42)
gkf5 = GroupKFold(n_splits=5)

year_dummies = pd.get_dummies(df["year"], prefix="year", drop_first=True, dtype=float)
X_raw_yd = pd.concat([df[FACTORS6], year_dummies], axis=1)

df_z = df.copy()
for col in FACTORS6:
    df_z[col] = df.groupby("year")[col].transform(lambda s: (s - s.mean()) / s.std(ddof=1))
X_z_yd = pd.concat([df_z[FACTORS6], year_dummies], axis=1)
y_all = df[TARGET]

track_a_specs = [
    ("선형회귀 (Raw + 연도더미)", LinearRegression(), X_raw_yd),
    ("랜덤포레스트 (Raw + 연도더미)", RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1), X_raw_yd),
    ("선형회귀 (연도내 Z + 연도더미)", LinearRegression(), X_z_yd),
    ("랜덤포레스트 (연도내 Z + 연도더미)", RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1), X_z_yd),
]

track_a_rows = []
for name, mdl, Xm in track_a_specs:
    res_kf = cross_validate(mdl, Xm, y_all, cv=cv5, scoring=("r2", "neg_root_mean_squared_error", "neg_mean_absolute_error"))
    res_gkf = cross_validate(mdl, Xm, y_all, cv=gkf5, groups=df["country_name"], scoring=("r2", "neg_root_mean_squared_error"))
    track_a_rows.append({
        "model": name,
        "cv5_r2": res_kf["test_r2"].mean(),
        "cv5_rmse": -res_kf["test_neg_root_mean_squared_error"].mean(),
        "cv5_mae": -res_kf["test_neg_mean_absolute_error"].mean(),
        "group_r2": res_gkf["test_r2"].mean(),
        "group_rmse": -res_gkf["test_neg_root_mean_squared_error"].mean(),
    })
track_a_df = pd.DataFrame(track_a_rows)
track_a_df.to_csv(os.path.join(TABLE_DIR, "track_a_cv_comparison.csv"), index=False, encoding="utf-8-sig")

# Fit Track A full OLS (Within-Year Z + Year Dummy) & RF for feature importance comparison
ols_a = sm.OLS(y_all, sm.add_constant(X_z_yd)).fit()
rf_a = RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1).fit(X_z_yd, y_all)

# ---------------------------------------------------------
# 4. Track B: 2025 Latest Cross-Section (N=145)
# ---------------------------------------------------------
X25 = df25[FACTORS6]
y25 = df25[TARGET]

track_b_specs = [
    ("OLS 다중선형회귀 (2025)", LinearRegression()),
    ("Ridge 회귀 (2025)", RidgeCV(alphas=np.logspace(-3, 2, 50))),
    ("랜덤포레스트 (2025)", RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1)),
]
track_b_rows = []
for name, mdl in track_b_specs:
    res = cross_validate(mdl, X25, y25, cv=cv5, scoring=("r2", "neg_root_mean_squared_error", "neg_mean_absolute_error"))
    track_b_rows.append({
        "model": name,
        "cv5_r2": res["test_r2"].mean(),
        "cv5_rmse": -res["test_neg_root_mean_squared_error"].mean(),
        "cv5_mae": -res["test_neg_mean_absolute_error"].mean(),
    })
track_b_df = pd.DataFrame(track_b_rows)
track_b_df.to_csv(os.path.join(TABLE_DIR, "track_b_cv_comparison.csv"), index=False, encoding="utf-8-sig")

ols_b = sm.OLS(y25, sm.add_constant(X25)).fit()
# Standardized OLS for Track B
X25_std = (X25 - X25.mean()) / X25.std(ddof=1)
y25_std = (y25 - y25.mean()) / y25.std(ddof=1)
ols_b_std = sm.OLS(y25_std, X25_std).fit()

# Save Track B regression table with VIF
reg_rows = []
X25_const = sm.add_constant(X25)
for i, col in enumerate(FACTORS6):
    r_val, _ = stats.pearsonr(y25, X25[col])
    reg_rows.append({
        "factor": col,
        "label_kr": FACTOR_LABELS_KR[col],
        "pearson_r": r_val,
        "raw_coef": ols_b.params[col],
        "std_beta": ols_b_std.params[col],
        "std_beta_ci_low": ols_b_std.conf_int().loc[col, 0],
        "std_beta_ci_high": ols_b_std.conf_int().loc[col, 1],
        "p_value": ols_b.pvalues[col],
        "vif": variance_inflation_factor(X25_const.values, i + 1),
    })
reg_df = pd.DataFrame(reg_rows)
reg_df.to_csv(os.path.join(TABLE_DIR, "track_b_ols_coefficients.csv"), index=False, encoding="utf-8-sig")

# ---------------------------------------------------------
# 5. What-If Simulation for South Korea (2025, N=145)
# ---------------------------------------------------------
kr = df25[df25["country_name"] == "Republic of Korea"].iloc[0]
top10_25 = df25.sort_values(TARGET, ascending=False).head(10)

top10_social = top10_25["social_support"].mean()
mean_freedom = df25["freedom_to_make_life_choices"].mean()
q75_freedom = df25["freedom_to_make_life_choices"].quantile(0.75)

b_gdp = ols_b.params["log_gdp_per_capita"]
b_soc = ols_b.params["social_support"]
b_fre = ols_b.params["freedom_to_make_life_choices"]
kr_pred_base = float(ols_b.predict(pd.DataFrame([np.r_[1.0, kr[FACTORS6].values]], columns=X25_const.columns)).iloc[0])

others_scores = df25[df25["country_name"] != "Republic of Korea"][TARGET]

def calc_rank_145(score: float) -> int:
    return int((others_scores > score).sum() + 1)

sim_specs = [
    ("현재 대한민국 (Baseline)", 0.0, 0.0, 0.0, "기준선 (유지)"),
    ("대조군: 1인당 GDP +10%", kr["log_gdp_per_capita"] * 0.10, 0.0, 0.0, f"GDP {kr['log_gdp_per_capita']:.3f}→{kr['log_gdp_per_capita']*1.1:.3f}"),
    ("시나리오 2-A: 삶의 선택 자유 → 글로벌 평균", 0.0, 0.0, mean_freedom - kr["freedom_to_make_life_choices"], f"자유 {kr['freedom_to_make_life_choices']:.3f}→{mean_freedom:.3f}"),
    ("시나리오 2-B: 삶의 선택 자유 → 상위 25%", 0.0, 0.0, q75_freedom - kr["freedom_to_make_life_choices"], f"자유 {kr['freedom_to_make_life_choices']:.3f}→{q75_freedom:.3f}"),
    ("시나리오 1: 사회적 지지 → Top 10 평균", 0.0, top10_social - kr["social_support"], 0.0, f"지지 {kr['social_support']:.3f}→{top10_social:.3f}"),
    ("시나리오 3-A: 지지 Top10 + 자유 글로벌 평균", 0.0, top10_social - kr["social_support"], mean_freedom - kr["freedom_to_make_life_choices"], "복합 개선 (보수적)"),
    ("시나리오 3-B: 지지 Top10 + 자유 상위 25%", 0.0, top10_social - kr["social_support"], q75_freedom - kr["freedom_to_make_life_choices"], "복합 개선 (적극적)"),
]

sim_rows = []
for label, dg, ds, dfre, note in sim_specs:
    dy = b_gdp * dg + b_soc * ds + b_fre * dfre
    new_score = kr[TARGET] + dy
    new_rank = calc_rank_145(new_score)
    sim_rows.append({
        "scenario": label,
        "detail": note,
        "delta_score": dy,
        "expected_score": new_score,
        "ols_pred_score": kr_pred_base + dy,
        "expected_rank_145": new_rank,
        "rank_gain": int(kr["clean_rank"] - new_rank),
    })
sim_df = pd.DataFrame(sim_rows)
sim_df.to_csv(os.path.join(TABLE_DIR, "korea_whatif_simulation.csv"), index=False, encoding="utf-8-sig")
print("\n[What-If Simulation Table]")
print(sim_df.round(3).to_string(index=False))

# ---------------------------------------------------------
# 6. Visualizations (4 Presentation-Grade Charts)
# ---------------------------------------------------------
# Color palette
NAVY = "#1B365D"
BLUE = "#2B6CB0"
TEAL = "#0D9488"
AMBER = "#D97706"
CORAL = "#E11D48"
SLATE = "#64748B"
LIGHT_GRAY = "#CBD5E1"

# === FIGURE 1: High-GDP Paradox & Korea Asymmetric Profile ===
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 6.0), gridspec_kw={"width_ratios": [1.15, 1.0]})

# Panel 1: Freedom vs Happiness in High-GDP vs Others
ax1.scatter(low_gdp["freedom_to_make_life_choices"], low_gdp[TARGET],
            color=LIGHT_GRAY, alpha=0.75, s=45, label="나머지 국가 (하위 75% GDP, N=108)")
ax1.scatter(high_gdp["freedom_to_make_life_choices"], high_gdp[TARGET],
            color=BLUE, alpha=0.85, s=65, edgecolor="white", linewidth=0.7,
            label="고소득 국가군 (상위 25% GDP, N=37)")

# Regression line within High-GDP
m_hi, b_hi = np.polyfit(high_gdp["freedom_to_make_life_choices"], high_gdp[TARGET], 1)
x_line = np.linspace(high_gdp["freedom_to_make_life_choices"].min() - 0.03,
                     high_gdp["freedom_to_make_life_choices"].max() + 0.03, 100)
ax1.plot(x_line, m_hi * x_line + b_hi, color=NAVY, linestyle="--", linewidth=2,
         label=f"고소득군 내 회귀선 (r = 0.649, p < 0.0001)")

# Highlight key countries
highlights = [
    ("Republic of Korea", "대한민국\n(6.040 / 67위)", CORAL, (-95, -28)),
    ("Finland", "핀란드 (7.764 / 1위)", TEAL, (-130, 8)),
    ("Costa Rica", "코스타리카 (7.439 / 4위)", AMBER, (-155, -6)),
    ("Japan", "일본 (6.130 / 61위)", SLATE, (15, -18)),
]
for cname, txt, col, offset in highlights:
    row = df25[df25["country_name"] == cname].iloc[0]
    ax1.scatter([row["freedom_to_make_life_choices"]], [row[TARGET]],
                color=col, s=130 if cname == "Republic of Korea" else 90,
                zorder=5, edgecolor="black", linewidth=1.0)
    ax1.annotate(txt,
                 xy=(row["freedom_to_make_life_choices"], row[TARGET]),
                 xytext=offset, textcoords="offset points",
                 fontsize=9.5, fontweight="bold" if cname == "Republic of Korea" else "normal",
                 color=col,
                 arrowprops=dict(arrowstyle="->", color=col, lw=1.0))

ax1.axvline(mean_freedom, color=SLATE, linestyle=":", linewidth=1.2)
ax1.text(mean_freedom - 0.015, 3.3, f"글로벌 평균\n({mean_freedom:.3f})", fontsize=8.5, color=SLATE, ha="right")
ax1.set_ylim(1.1, 8.25)
ax1.set_title("고소득국의 역설: 소득 상위권(N=37) 내 행복의 분기점", fontsize=12.5, fontweight="bold", pad=10)
ax1.set_xlabel("삶의 선택 자유 기여분 (freedom_to_make_life_choices)", fontsize=10.5)
ax1.set_ylabel("행복 점수 (life_evaluation, 2025)", fontsize=10.5)
ax1.legend(loc="lower right", fontsize=8.5, frameon=True)
ax1.grid(alpha=0.25)

# Panel 2: Korea's Global Percentile Rank across 6 factors (higher % = better, 100% = #1)
kr_ranks = []
for f in FACTORS6:
    s = df25[f]
    rk = int((s > kr[f]).sum() + 1)
    top_pct = (rk / len(s)) * 100
    percentile_score = (1 - (rk - 1) / (len(s) - 1)) * 100
    kr_ranks.append({"factor": FACTOR_LABELS_KR[f], "rank": rk, "top_pct": top_pct, "pct_score": percentile_score})
kr_rank_df = pd.DataFrame(kr_ranks).sort_values("pct_score", ascending=True)

colors_p2 = [CORAL if p < 45 else (SLATE if p < 70 else TEAL) for p in kr_rank_df["pct_score"]]
bars = ax2.barh(kr_rank_df["factor"], kr_rank_df["pct_score"], color=colors_p2, height=0.58)
ax2.axvline(50, color=SLATE, linestyle="--", linewidth=1.1)
ax2.text(51, -0.45, "글로벌 중위권 (50%)", fontsize=8.5, color=SLATE)

for bar, (_, rrow) in zip(bars, kr_rank_df.iterrows()):
    ax2.text(bar.get_width() + 1.8, bar.get_y() + bar.get_height() / 2,
             f"{rrow['rank']}위/145국 (상위 {rrow['top_pct']:.1f}%)",
             va="center", fontsize=9.5, fontweight="bold" if rrow["pct_score"] < 45 or rrow["pct_score"] > 80 else "normal")

ax2.set_xlim(0, 128)
ax2.set_title("2025년 대한민국 6대 요인 글로벌 상대 위치 (높을수록 상위권)", fontsize=12.5, fontweight="bold", pad=10)
ax2.set_xlabel("글로벌 백분위 점수 (100% = 세계 1위)", fontsize=10.5)
ax2.grid(axis="x", alpha=0.25)

fig.suptitle("핵심 진단: 대한민국은 최상위 하드웨어(건강·GDP)와 최하위 심리·관계 소프트웨어의 불균형 상태",
             fontsize=14, fontweight="bold", y=1.01)
plt.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "fig1_high_gdp_paradox_and_korea.png"), bbox_inches="tight")
plt.close(fig)

# === FIGURE 2: Continent Disparities & Standardized Beta vs Pearson r ===
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.8), gridspec_kw={"width_ratios": [1.05, 1.05]})

cont_order = df25.groupby("continent")[TARGET].mean().sort_values(ascending=False).index.tolist()
cont_kr = {
    "Oceania": "오세아니아",
    "North America": "북미",
    "Europe": "유럽",
    "South America": "남미",
    "Asia": "아시아",
    "Africa": "아프리카",
}
data_by_cont = [df25[df25["continent"] == c][TARGET].values for c in cont_order]
bp = ax1.boxplot(data_by_cont, patch_artist=True, widths=0.52, showfliers=False)
box_colors = [TEAL, BLUE, BLUE, AMBER, CORAL, SLATE]
for patch, c in zip(bp["boxes"], box_colors):
    patch.set_facecolor(c)
    patch.set_alpha(0.35)
    patch.set_edgecolor(c)
for median in bp["medians"]:
    median.set_color("black")
    median.set_linewidth(1.8)

rng = np.random.default_rng(42)
for i, (c, vals) in enumerate(zip(cont_order, data_by_cont), start=1):
    xs = rng.normal(i, 0.07, size=len(vals))
    ax1.scatter(xs, vals, alpha=0.6, s=25, color=box_colors[i - 1])

# Mark South Korea in Asia
asia_idx = cont_order.index("Asia") + 1
ax1.scatter([asia_idx], [kr[TARGET]], color=CORAL, s=110, edgecolor="black", zorder=6)
ax1.annotate(f"한국 ({kr[TARGET]:.3f})", xy=(asia_idx, kr[TARGET]), xytext=(asia_idx - 0.85, kr[TARGET] + 0.85),
             fontsize=9, fontweight="bold", color=CORAL,
             arrowprops=dict(arrowstyle="->", color=CORAL))

ax1.set_xticks(range(1, len(cont_order) + 1))
ax1.set_xticklabels([f"{cont_kr[c]}\n(n={len(d)})" for c, d in zip(cont_order, data_by_cont)], fontsize=9.5)
ax1.set_ylabel("행복 점수 (2025)", fontsize=10.5)
ax1.set_title(f"2025년 대륙별 행복도 격차 (ANOVA F={f_cont:.2f}, p={p_cont:.1e})", fontsize=12, fontweight="bold")
ax1.grid(axis="y", alpha=0.25)

# Panel 2: Standardized Beta vs Pearson r
reg_sorted = reg_df.sort_values("std_beta", ascending=True)
y_pos = np.arange(len(reg_sorted))
h = 0.36
ax2.barh(y_pos + h / 2, reg_sorted["pearson_r"], height=h, color=LIGHT_GRAY, edgecolor=SLATE, label="단순 상관계수 (Pearson r)")
ax2.barh(y_pos - h / 2, reg_sorted["std_beta"], height=h,
         color=[CORAL if f in ("social_support", "freedom_to_make_life_choices") else BLUE for f in reg_sorted["factor"]],
         label="표준화 회귀계수 (Std. β, 2025 OLS)")

for yp, (_, row) in zip(y_pos, reg_sorted.iterrows()):
    sig = "***" if row["p_value"] < 0.001 else ("*" if row["p_value"] < 0.05 else " (비유의)")
    ax2.text(max(row["std_beta"], 0) + 0.015, yp - h / 2, f"β={row['std_beta']:+.3f}{sig}", va="center", fontsize=9, fontweight="bold")
    ax2.text(max(row["pearson_r"], 0) + 0.015, yp + h / 2, f"r={row['pearson_r']:+.3f}", va="center", fontsize=8.5, color=SLATE)

ax2.axvline(0, color="black", linewidth=0.8)
ax2.set_yticks(y_pos)
ax2.set_yticklabels(reg_sorted["label_kr"], fontsize=10)
ax2.set_xlim(-0.12, 1.02)
ax2.set_xlabel("영향력 크기 (상관계수 r vs 표준화 계수 β)", fontsize=10.5)
ax2.set_title("다중회귀 검증: GDP(r=0.74)보다 '사회적 지지·선택 자유'의 한계효과(β)가 압도적", fontsize=11.5, fontweight="bold")
ax2.legend(loc="lower right", fontsize=9)
ax2.grid(axis="x", alpha=0.25)

plt.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "fig2_statistical_drivers_2025.png"), bbox_inches="tight")
plt.close(fig)

# === FIGURE 3: Track A & B Model Comparison + Feature Importance ===
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.8), gridspec_kw={"width_ratios": [1.1, 1.0]})

# Panel 1: CV R2 comparison across Track A & Track B
comp_labels = [
    "트랙A\n선형회귀\n(Raw+더미)",
    "트랙A\n랜덤포레스트\n(Raw+더미)",
    "트랙A\n선형회귀\n(연도Z+더미)",
    "트랙A\n랜덤포레스트\n(연도Z+더미)",
    "트랙B\nOLS\n(2025)",
    "트랙B\nRidge\n(2025)",
    "트랙B\n랜덤포레스트\n(2025)",
]
cv_r2_vals = list(track_a_df["cv5_r2"]) + list(track_b_df["cv5_r2"])
bar_cols = [BLUE, SLATE, BLUE, TEAL, CORAL, AMBER, SLATE]
x_idx = np.arange(len(comp_labels))
bars = ax1.bar(x_idx, cv_r2_vals, color=bar_cols, width=0.56)
for b, v in zip(bars, cv_r2_vals):
    ax1.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.3f}", ha="center", fontsize=9.5, fontweight="bold")

ax1.axvline(3.5, color="black", linestyle="--", linewidth=1.0, alpha=0.6)
ax1.text(1.5, 0.96, "트랙 A: 2019~2025 패널 (N=1,013)", ha="center", fontsize=10, fontweight="bold", color=NAVY)
ax1.text(5.0, 0.96, "트랙 B: 2025 단면 (N=145)", ha="center", fontsize=10, fontweight="bold", color=CORAL)
ax1.set_ylim(0, 1.03)
ax1.set_xticks(x_idx)
ax1.set_xticklabels(comp_labels, fontsize=8.5)
ax1.set_ylabel("5-Fold 교차검증 R² (높을수록 우수)", fontsize=10.5)
ax1.set_title("예측모델 성능 비교: 연도내 표준화 효과 및 2025 OLS 우수성", fontsize=11.5, fontweight="bold")
ax1.grid(axis="y", alpha=0.25)

# Panel 2: Track A Feature Importance (RF Gini Importance vs OLS |Beta| normalized to 100%)
rf_imp = pd.Series(rf_a.feature_importances_, index=X_z_yd.columns)[FACTORS6]
rf_imp_pct = (rf_imp / rf_imp.sum()) * 100
ols_imp = ols_a.params[FACTORS6].abs()
ols_imp_pct = (ols_imp / ols_imp.sum()) * 100

imp_df = pd.DataFrame({
    "label": [FACTOR_LABELS_KR[f] for f in FACTORS6],
    "rf_pct": rf_imp_pct.values,
    "ols_pct": ols_imp_pct.values,
}).sort_values("rf_pct", ascending=True)

y_p = np.arange(len(imp_df))
ax2.barh(y_p - 0.18, imp_df["ols_pct"], height=0.34, color=BLUE, label="트랙A 선형회귀 (|표준화 β| 비중 %)")
ax2.barh(y_p + 0.18, imp_df["rf_pct"], height=0.34, color=TEAL, label="트랙A 랜덤포레스트 (변수 중요도 %)")

for yp, (_, r) in zip(y_p, imp_df.iterrows()):
    ax2.text(r["ols_pct"] + 0.8, yp - 0.18, f"{r['ols_pct']:.1f}%", va="center", fontsize=8.5, color=BLUE, fontweight="bold")
    ax2.text(r["rf_pct"] + 0.8, yp + 0.18, f"{r['rf_pct']:.1f}%", va="center", fontsize=8.5, color=TEAL, fontweight="bold")

ax2.set_yticks(y_p)
ax2.set_yticklabels(imp_df["label"], fontsize=10)
ax2.set_xlim(0, 72)
ax2.set_xlabel("상대적 변수 중요도 비중 (6대 요인 합계 = 100%)", fontsize=10.5)
ax2.set_title("두 알고리즘 모두 '사회적 지지'를 압도적 1순위 동인으로 지목", fontsize=11.5, fontweight="bold")
ax2.legend(loc="lower right", fontsize=9)
ax2.grid(axis="x", alpha=0.25)

plt.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "fig3_model_comparison_and_importance.png"), bbox_inches="tight")
plt.close(fig)

# === FIGURE 4: South Korea What-If Simulation (Score & Global Rank) ===
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 6.0), gridspec_kw={"width_ratios": [1.15, 1.0]})

sim_plot = sim_df.copy()
y_s = np.arange(len(sim_plot))
bar_c4 = [SLATE, LIGHT_GRAY, AMBER, AMBER, BLUE, TEAL, CORAL]

bars = ax1.barh(y_s, sim_plot["expected_score"], color=bar_c4, height=0.58, edgecolor="black", linewidth=0.5)
ax1.axvline(kr[TARGET], color=SLATE, linestyle="--", linewidth=1.2)
for yp, (_, row) in zip(y_s, sim_plot.iterrows()):
    delta_txt = f" ({row['delta_score']:+.3f}점)" if row["delta_score"] > 0 else " (현재)"
    ax1.text(row["expected_score"] + 0.03, yp,
             f"{row['expected_score']:.3f}점{delta_txt} → {row['expected_rank_145']}위",
             va="center", fontsize=9.2, fontweight="bold" if yp >= 4 else "normal")

ax1.set_yticks(y_s)
ax1.set_yticklabels(sim_plot["scenario"], fontsize=9.5)
ax1.set_xlim(5.5, 7.65)
ax1.set_xlabel("예상 행복 점수 (2025년 Track B OLS 모델 기준)", fontsize=10.5)
ax1.set_title("시나리오별 대한민국 예상 행복 점수 및 순위", fontsize=12, fontweight="bold")
ax1.grid(axis="x", alpha=0.25)

# Panel 2: Rank curve across 145 countries with Korea scenarios overlaid
df25_sorted = df25.sort_values(TARGET, ascending=False).reset_index(drop=True)
df25_sorted["rk"] = np.arange(1, len(df25_sorted) + 1)
ax2.plot(df25_sorted["rk"], df25_sorted[TARGET], color=LIGHT_GRAY, linewidth=3, label="2025년 전 세계 145개국 분포 곡선")

# Plot Korea points on the curve (zoomed focus on Rank 1~85 for crisp readability)
for idx, (_, row) in enumerate(sim_plot.iterrows()):
    if idx == 1:
        ax2.scatter([row["expected_rank_145"]], [row["expected_score"]], color=SLATE, s=75, marker="s", zorder=5)
        ax2.annotate(f"GDP+10%: {row['expected_rank_145']}위\n(6.133점)",
                     xy=(row["expected_rank_145"], row["expected_score"]),
                     xytext=(-82, 26), textcoords="offset points",
                     fontsize=8.5, color=SLATE,
                     arrowprops=dict(arrowstyle="->", color=SLATE, lw=1.0))
    elif idx in (0, 3, 4, 5, 6):
        c_pt = bar_c4[idx]
        ax2.scatter([row["expected_rank_145"]], [row["expected_score"]], color=c_pt, s=110, edgecolor="black", zorder=6)
        short_lbl = {
            0: "현재: 67위 (6.040점)",
            3: "자유 상위25%: 47위",
            4: "지지 Top10: 40위",
            5: "복합 A: 31위",
            6: "복합 B: 17위\n(6.890점, ↑50계단)",
        }[idx]
        offs = {
            0: (-12, -38),
            3: (10, -32),
            4: (-88, 28),
            5: (10, -30),
            6: (-115, 24),
        }[idx]
        ax2.annotate(short_lbl,
                     xy=(row["expected_rank_145"], row["expected_score"]),
                     xytext=offs, textcoords="offset points",
                     fontsize=9, fontweight="bold" if idx in (0, 6) else "normal",
                     color=c_pt if idx != 0 else "black",
                     arrowprops=dict(arrowstyle="->", color=c_pt if idx != 0 else "black", lw=1.1))

ax2.set_xlim(90, 1)
ax2.set_ylim(5.1, 7.95)
ax2.set_xlabel("글로벌 행복 순위 (145개국 중 상위 90위 구간, 오른쪽이 상위권)", fontsize=10.5)
ax2.set_ylabel("행복 점수", fontsize=10.5)
ax2.set_title("대한민국 순위 도약 궤적 (67위 → 최대 17위, +50계단)", fontsize=12, fontweight="bold")
ax2.legend(loc="lower right", fontsize=9)
ax2.grid(alpha=0.25)

fig.suptitle("What-If 시뮬레이션: GDP +10%(+0.093점)보다 '사회적 지지 + 선택 자유' 개선(+0.850점)이 9배 이상 강력",
             fontsize=13.5, fontweight="bold", y=1.01)
plt.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "fig4_korea_whatif_simulation.png"), bbox_inches="tight")
plt.close(fig)

print(f"\n[Done] Saved CSVs to {TABLE_DIR} and 4 figures to {FIG_DIR}")

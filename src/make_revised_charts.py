"""Generate updated high-resolution charts for the revised PPT slides (Slides 3, 4, 5)."""
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE_DIR = r"C:\Users\samsung\Desktop\final"
DATA_PATH = os.path.join(BASE_DIR, "data", "World_Happiness_Report_2019_to_2025_Decomposition.csv")
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

NAVY = "#0F172A"
BLUE = "#2563EB"
TEAL = "#0D9488"
RED = "#DC2626"
SLATE = "#64748B"


def make_korea_percentile_only():
    """Slide 3: Only South Korea's 2025 global percentile ranks across the 6 factors, highlighting 102nd place."""
    raw = pd.read_csv(DATA_PATH).dropna().copy()
    df25 = raw[raw["year"] == 2025].copy().reset_index(drop=True)
    n_tot = len(df25)  # 145

    factors = [
        ("healthy_life_expectancy", "건강수명"),
        ("log_gdp_per_capita", "1인당 GDP (log)"),
        ("perceptions_of_corruption", "부패 인식(청렴도)"),
        ("social_support", "사회적 지지"),
        ("generosity", "관용(기부)"),
        ("freedom_to_make_life_choices", "삶의 선택 자유"),
    ]
    kor = df25[df25["country_name"] == "Republic of Korea"].iloc[0]

    labels, pcts, ranks = [], [], []
    for col, kr in factors:
        rk = int((df25[col] > kor[col]).sum() + 1)
        pct = (n_tot - rk + 1) / n_tot * 100.0
        labels.append(kr)
        pcts.append(pct)
        ranks.append(rk)

    # Reverse so highest is at top
    labels = labels[::-1]
    pcts = pcts[::-1]
    ranks = ranks[::-1]

    colors = []
    for lbl in labels:
        if lbl == "삶의 선택 자유":
            colors.append(RED)
        elif lbl in ("건강수명", "1인당 GDP (log)"):
            colors.append(TEAL)
        else:
            colors.append("#94A3B8")

    fig, ax = plt.subplots(figsize=(8.2, 4.7), dpi=220)
    fig.patch.set_facecolor("white")

    bars = ax.barh(labels, pcts, color=colors, height=0.58)
    ax.axvline(50, color="#475569", linestyle="--", linewidth=1.2)
    ax.text(51.5, 5.38, "글로벌 중위권 (50%)", fontsize=9, color="#475569", fontweight="bold")

    ax.set_xlim(0, 118)
    ax.set_xlabel("글로벌 백분위 점수 (100% = 세계 1위)", fontsize=10.5, fontweight="bold")
    ax.set_title("2025년 대한민국 6대 요인 글로벌 상대 위치 (N=145개국)", fontsize=12.5, fontweight="bold", color=NAVY, pad=12)
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for b, p, rk, lbl in zip(bars, pcts, ranks, labels):
        top_pct = 100 - p
        if lbl == "삶의 선택 자유":
            txt = f"  {rk}위 / {n_tot}개국 (하위 {100 - (n_tot - rk) / n_tot * 100:.1f}% → 하위 30.1%)"
            ax.text(p + 1.0, b.get_y() + b.get_height() / 2, f"{rk}위 / {n_tot}개국 (하위 30.1%!)",
                    va="center", fontsize=10.5, fontweight="bold", color=RED)
        else:
            ax.text(p + 1.0, b.get_y() + b.get_height() / 2, f"{rk}위 / {n_tot}개국 (상위 {100 - p:.1f}%)",
                    va="center", fontsize=9.5, fontweight="bold", color=NAVY)

    # Highlight y-tick label for freedom
    for ticklabel in ax.get_yticklabels():
        if ticklabel.get_text() == "삶의 선택 자유":
            ticklabel.set_color(RED)
            ticklabel.set_fontweight("bold")
            ticklabel.set_fontsize(11)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig1_korea_percentile_only.png")
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


def make_freedom_only_simulation():
    """Slide 4: Prediction Model & What-If Simulation focused strictly on freedom_to_make_life_choices vs GDP +10% control."""
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.6), dpi=220)
    fig.patch.set_facecolor("white")

    # Left: Bar comparison of Freedom scenarios vs GDP +10% control
    ax = axes[0]
    scenarios = [
        "현재 대한민국\n(선택 자유 102위)",
        "대조군:\n1인당 GDP +10%",
        "시나리오 1:\n선택 자유 → 글로벌 평균",
        "시나리오 2:\n선택 자유 → 상위 25%",
    ]
    scores = [6.040, 6.133, 6.145, 6.383]
    ranks_lbl = ["6.040점 (67위)", "6.133점 (61위, +6)", "6.145점 (59위, +8)", "6.383점 (47위, +20)"]
    cols = [SLATE, "#CBD5E1", "#F59E0B", BLUE]

    bars = ax.barh(scenarios, scores, color=cols, height=0.52)
    ax.axvline(6.040, color=NAVY, linestyle="--", linewidth=1.2)
    ax.set_xlim(5.75, 6.68)
    ax.set_xlabel("예상 행복 점수 (2025 OLS 모델 기준)", fontsize=10, fontweight="bold")
    ax.set_title("삶의 선택 자유 개선 시 예상 점수 & 글로벌 순위", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for idx, (b, sc, rl) in enumerate(zip(bars, scores, ranks_lbl)):
        fw = "bold" if idx >= 2 else "normal"
        col_t = BLUE if idx == 3 else NAVY
        ax.text(sc + 0.012, b.get_y() + b.get_height() / 2, rl, va="center", fontsize=9.5, fontweight="bold" if idx == 3 else "medium", color=col_t)

    # Right: Global Rank Curve showing Korea's jump (67 -> 59 -> 47)
    ax2 = axes[1]
    raw = pd.read_csv(DATA_PATH).dropna().copy()
    df25 = raw[raw["year"] == 2025].sort_values("life_evaluation_(3-year_average)", ascending=False).reset_index(drop=True)
    df25["rank"] = np.arange(1, len(df25) + 1)
    sub = df25[df25["rank"] <= 90]

    ax2.plot(sub["rank"], sub["life_evaluation_(3-year_average)"], color="#CBD5E1", linewidth=2.2, label="2025 전 세계 국가 분포")
    pts = [
        (67, 6.040, "현재: 67위\n(6.040점)", SLATE, (-4, -0.35)),
        (61, 6.133, "GDP+10%: 61위", "#94A3B8", (14, -0.18)),
        (59, 6.145, "자유 글로벌평균: 59위", "#D97706", (-12, 0.25)),
        (47, 6.383, "자유 상위25%: 47위\n(+20단계 도약!)", BLUE, (-10, 0.32)),
    ]
    for rk, sc, lbl, col, (dx, dy) in pts:
        ax2.scatter([rk], [sc], color=col, s=75, zorder=5)
        ax2.annotate(lbl, xy=(rk, sc), xytext=(rk + dx, sc + dy),
                     arrowprops=dict(arrowstyle="-", color=col, lw=1.0),
                     fontsize=9, fontweight="bold", color=col, ha="center")

    ax2.invert_xaxis()
    ax2.set_xlim(90, 20)
    ax2.set_ylim(5.45, 7.15)
    ax2.set_xlabel("글로벌 행복 순위 (145개국 중, 오른쪽이 상위권)", fontsize=10, fontweight="bold")
    ax2.set_ylabel("행복 점수", fontsize=10, fontweight="bold")
    ax2.set_title("선택 자유 단독 개선에 따른 한국 순위 도약 궤적", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(True, linestyle="--", alpha=0.25)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout(pad=1.5)
    out = os.path.join(FIG_DIR, "fig4_freedom_only_simulation.png")
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


def make_opensurvey_only_chart():
    """Slide 5: Only Opensurvey 2025 college student future anxiety causes."""
    fig, ax = plt.subplots(figsize=(7.6, 4.3), dpi=220)
    fig.patch.set_facecolor("white")

    causes = [
        "노후·사회적 변화",
        "AI·급격한 기술 변화",
        "주거 불안 (주택 가격 등)",
        "자산 형성의 막막함",
        "불확실한 미래 소득",
        "불확실한 진로 / 일자리",
    ]
    vals = [23.0, 25.8, 34.4, 43.5, 54.7, 67.1]
    colors = ["#94A3B8", "#94A3B8", "#64748B", "#64748B", "#3B82F6", "#1D4ED8"]

    bars = ax.barh(causes, vals, color=colors, height=0.58)
    ax.set_xlim(0, 82)
    ax.set_xlabel("응답 비율 (%)", fontsize=10.5, fontweight="bold")
    ax.set_title("대학생 미래 불안 원인 TOP 6 (10명 중 약 7명이 미래 불안)", fontsize=12, fontweight="bold", color=NAVY, pad=12)
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for b, v in zip(bars, vals):
        ax.text(v + 1.5, b.get_y() + b.get_height() / 2, f"{v:.1f}%",
                va="center", fontsize=10.5, fontweight="bold", color=NAVY)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig6_opensurvey_only.png")
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    make_korea_percentile_only()
    make_freedom_only_simulation()
    make_opensurvey_only_chart()

"""Generate Lovable-styled high-aesthetic charts for the 12-slide presentation."""
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE_DIR = r"C:\Users\samsung\Desktop\final"
DATA_PATH = os.path.join(BASE_DIR, "data", "World_Happiness_Report_2019_to_2025_Decomposition.csv")
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

BG = "#FCFBF8"
CREAM = "#F7F4ED"
CHARCOAL = "#1C1C1C"
MUTED = "#5F5F5D"
GRID = "#ECEAE4"
TEAL = "#0F766E"
BLUE = "#2563EB"
AMBER = "#D97706"
ROSE = "#E11D48"


def make_s2_whr_lovable():
    raw = pd.read_csv(DATA_PATH).dropna().copy()
    df25 = raw[raw["year"] == 2025].copy().reset_index(drop=True)
    n_tot = len(df25)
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

    labels, pcts, ranks = labels[::-1], pcts[::-1], ranks[::-1]
    colors = [ROSE if l == "삶의 선택 자유" else (TEAL if l in ("건강수명", "1인당 GDP (log)") else "#B8B5AD") for l in labels]

    fig, ax = plt.subplots(figsize=(8.2, 4.7), dpi=240)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    bars = ax.barh(labels, pcts, color=colors, height=0.55, edgecolor="none", zorder=3)
    ax.axvline(50, color=MUTED, linestyle="--", linewidth=1.2, zorder=2)
    ax.text(51.5, 5.42, "글로벌 중위권 (50%)", fontsize=9.2, color=MUTED, fontweight="bold")

    ax.set_xlim(0, 122)
    ax.set_xlabel("글로벌 백분위 점수 (100% = 세계 1위)", fontsize=10.5, fontweight="bold", color=CHARCOAL)
    ax.set_title("2025 대한민국 6대 요인 글로벌 상대 위치 (N=145)", fontsize=12.5, fontweight="bold", color=CHARCOAL, pad=12)
    ax.grid(axis="x", color=GRID, linestyle="-", linewidth=0.9, zorder=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color("#D6D3CD")
    ax.spines["bottom"].set_color("#D6D3CD")

    for b, p, rk, lbl in zip(bars, pcts, ranks, labels):
        if lbl == "삶의 선택 자유":
            ax.text(p + 1.5, b.get_y() + b.get_height() / 2, f"{rk}위 / {n_tot}개국  ★ 하위 30.1%",
                    va="center", fontsize=10.5, fontweight="bold", color=ROSE,
                    bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFF1F2", edgecolor="#FECDD3", lw=1))
        else:
            ax.text(p + 1.5, b.get_y() + b.get_height() / 2, f"{rk}위 (상위 {100 - p:.1f}%)",
                    va="center", fontsize=9.5, fontweight="bold", color=CHARCOAL)

    for tl in ax.get_yticklabels():
        if tl.get_text() == "삶의 선택 자유":
            tl.set_color(ROSE)
            tl.set_fontweight("bold")
            tl.set_fontsize(11)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig1_lovable.png")
    fig.savefig(out, dpi=240, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("Saved:", out)


def make_s3_freedom_lovable():
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.5), dpi=240)
    fig.patch.set_facecolor(BG)

    # Left: Bar comparison
    ax = axes[0]
    ax.set_facecolor(BG)
    scenarios = [
        "현재 대한민국\n(선택 자유 102위)",
        "대조군:\n1인당 GDP +10%",
        "시나리오 1:\n선택 자유 → 글로벌 평균",
        "시나리오 2:\n선택 자유 → 상위 25%",
    ]
    scores = [6.040, 6.133, 6.145, 6.383]
    ranks_lbl = ["6.040점 (67위)", "6.133점 (61위, +6)", "6.145점 (59위, +8)", "6.383점 (47위, +20단계!)"]
    cols = ["#8C8A84", "#D6D3CD", AMBER, BLUE]

    bars = ax.barh(scenarios, scores, color=cols, height=0.5, zorder=3)
    ax.axvline(6.040, color=CHARCOAL, linestyle="--", linewidth=1.2, zorder=2)
    ax.set_xlim(5.75, 6.72)
    ax.set_xlabel("예상 행복 점수 (2025 OLS 모델 기준)", fontsize=10, fontweight="bold", color=CHARCOAL)
    ax.set_title("삶의 선택 자유 개선 시 예상 점수 & 순위", fontsize=12, fontweight="bold", color=CHARCOAL, pad=10)
    ax.grid(axis="x", color=GRID, linestyle="-", linewidth=0.9, zorder=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color("#D6D3CD")
    ax.spines["bottom"].set_color("#D6D3CD")

    for idx, (b, sc, rl) in enumerate(zip(bars, scores, ranks_lbl)):
        if idx == 3:
            ax.text(sc + 0.015, b.get_y() + b.get_height() / 2, rl, va="center", fontsize=10, fontweight="bold", color=BLUE,
                    bbox=dict(boxstyle="round,pad=0.22", facecolor="#EFF6FF", edgecolor="#BFDBFE", lw=1))
        else:
            ax.text(sc + 0.015, b.get_y() + b.get_height() / 2, rl, va="center", fontsize=9.5, fontweight="medium", color=CHARCOAL)

    # Right: Smooth Curve with gradient fill
    ax2 = axes[1]
    ax2.set_facecolor(BG)
    raw = pd.read_csv(DATA_PATH).dropna().copy()
    df25 = raw[raw["year"] == 2025].sort_values("life_evaluation_(3-year_average)", ascending=False).reset_index(drop=True)
    df25["rank"] = np.arange(1, len(df25) + 1)
    sub = df25[df25["rank"] <= 90]

    ax2.plot(sub["rank"], sub["life_evaluation_(3-year_average)"], color="#94A3B8", linewidth=2.4, zorder=2)
    ax2.fill_between(sub["rank"], 5.4, sub["life_evaluation_(3-year_average)"], color="#E2E8F0", alpha=0.35, zorder=1)

    pts = [
        (67, 6.040, "현재: 67위\n(6.040점)", MUTED, (-5, -0.34)),
        (61, 6.133, "GDP+10%: 61위", "#78716C", (15, -0.18)),
        (59, 6.145, "글로벌평균: 59위", AMBER, (-12, 0.24)),
        (47, 6.383, "★ 선택 자유 상위 25%\n47위 (+20단계 도약!)", BLUE, (-10, 0.34)),
    ]
    for rk, sc, lbl, col, (dx, dy) in pts:
        ax2.scatter([rk], [sc], color=col, s=85 if rk == 47 else 65, zorder=5, edgecolors="white", linewidth=1.5)
        ax2.annotate(lbl, xy=(rk, sc), xytext=(rk + dx, sc + dy),
                     arrowprops=dict(arrowstyle="->", color=col, lw=1.2),
                     fontsize=9.2, fontweight="bold", color=col, ha="center")

    ax2.invert_xaxis()
    ax2.set_xlim(90, 20)
    ax2.set_ylim(5.45, 7.15)
    ax2.set_xlabel("글로벌 행복 순위 (145개국 중, 오른쪽이 상위권)", fontsize=10, fontweight="bold", color=CHARCOAL)
    ax2.set_ylabel("행복 점수", fontsize=10, fontweight="bold", color=CHARCOAL)
    ax2.set_title("선택 자유 단독 개선에 따른 순위 도약 궤적", fontsize=12, fontweight="bold", color=CHARCOAL, pad=10)
    ax2.grid(True, color=GRID, linestyle="-", linewidth=0.8, zorder=0)
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    ax2.spines["left"].set_color("#D6D3CD")
    ax2.spines["bottom"].set_color("#D6D3CD")

    plt.tight_layout(pad=1.6)
    out = os.path.join(FIG_DIR, "fig4_lovable.png")
    fig.savefig(out, dpi=240, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    make_s2_whr_lovable()
    make_s3_freedom_lovable()

"""Generate high-resolution charts for the final persuasion PPT."""
import os
import matplotlib.pyplot as plt
import numpy as np

BASE_DIR = r"C:\Users\samsung\Desktop\final"
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

COLOR_A = "#64748B"   # Slate gray (Control)
COLOR_B = "#2563EB"   # Vivid blue (Treatment)
COLOR_TEAL = "#0D9488"
COLOR_WARN = "#DC2626"
COLOR_NAVY = "#0F172A"


def make_ab_test_charts():
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8), dpi=220)
    fig.patch.set_facecolor("white")

    # Panel 1: Overall CTR (%)
    ax = axes[0]
    ctrs = [60.0, 81.8]
    bars = ax.bar(["A안 (통제군)\nn=10", "B안 (실험군)\nn=11"], ctrs, color=[COLOR_A, COLOR_B], width=0.52)
    ax.set_ylim(0, 108)
    ax.set_ylabel("클릭 전환율 CTR (%)", fontsize=10.5, fontweight="bold")
    ax.set_title("① 전체 클릭률 (CTR)", fontsize=12, fontweight="bold", color=COLOR_NAVY, pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    labels = ["60.0%\n(6/10건)", "81.8%\n(9/11건)"]
    for b, lbl in zip(bars, labels):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 2.5, lbl,
                ha="center", va="bottom", fontsize=10, fontweight="bold", color=COLOR_NAVY)
    ax.annotate("+21.8%p", xy=(1, 88), xytext=(0.42, 97),
                arrowprops=dict(arrowstyle="->", color=COLOR_B, lw=1.5),
                fontsize=10.5, fontweight="bold", color=COLOR_B, ha="center")

    # Panel 2: Autonomy Score (1-7)
    ax = axes[1]
    scores = [5.00, 5.89]
    bars2 = ax.bar(["A안 (클릭)\nn=6", "B안 (클릭)\nn=9"], scores, color=[COLOR_A, COLOR_TEAL], width=0.52)
    ax.set_ylim(0, 8.0)
    ax.axhline(4.0, color="#94A3B8", linestyle=":", linewidth=1.3)
    ax.text(0.5, 4.15, "B안 최소 점수 4점 이상", fontsize=8.5, color="#FFFFFF", fontweight="bold",
            ha="center", bbox=dict(boxstyle="round,pad=0.2", facecolor="#475569", edgecolor="none", alpha=0.85))
    ax.set_ylabel("자율성 도움 점수 (1~7점)", fontsize=10.5, fontweight="bold")
    ax.set_title("② 주체적 탐색 도움 점수", fontsize=12, fontweight="bold", color=COLOR_NAVY, pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    score_lbls = ["5.00점\n(중앙값 5.0)", "5.89점\n(중앙값 6.0)"]
    for b, lbl in zip(bars2, score_lbls):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.18, lbl,
                ha="center", va="bottom", fontsize=10, fontweight="bold", color=COLOR_NAVY)
    ax.annotate("+0.89점", xy=(1, 6.75), xytext=(0.42, 7.35),
                arrowprops=dict(arrowstyle="->", color=COLOR_TEAL, lw=1.5),
                fontsize=10.5, fontweight="bold", color=COLOR_TEAL, ha="center")

    # Panel 3: Device CTR & Median Dwell Time
    ax = axes[2]
    x = np.arange(2)
    w = 0.34
    a_dev = [75.0, 50.0]
    b_dev = [100.0, 60.0]
    b1 = ax.bar(x - w / 2, a_dev, width=w, label="A안 (통제군)", color=COLOR_A)
    b2 = ax.bar(x + w / 2, b_dev, width=w, label="B안 (실험군)", color=COLOR_B)
    ax.set_xticks(x)
    ax.set_xticklabels(["모바일\n(A:4 / B:6)", "데스크톱\n(A:6 / B:5)"], fontsize=10)
    ax.set_ylim(0, 118)
    ax.set_ylabel("기기별 CTR (%)", fontsize=10.5, fontweight="bold")
    ax.set_title("③ 기기별 CTR (모바일 100% 달성)", fontsize=12, fontweight="bold", color=COLOR_NAVY, pad=10)
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bars_g in (b1, b2):
        for b in bars_g:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{b.get_height():.0f}%",
                    ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=COLOR_NAVY)

    plt.tight_layout(pad=1.6)
    out = os.path.join(FIG_DIR, "fig5_ab_test_results_real.png")
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


def make_student_anxiety_chart():
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.4), dpi=220)
    fig.patch.set_facecolor("white")

    # Left: Opensurvey 2025 Causes of Future Anxiety
    ax = axes[0]
    causes = [
        "노후·사회적 변화",
        "AI·급격한 기술 변화",
        "주거 불안",
        "자산 형성 막막함",
        "불확실한 미래 소득",
        "불확실한 진로/일자리",
    ]
    vals = [23.0, 25.8, 34.4, 43.5, 54.7, 67.1]
    colors = ["#94A3B8", "#94A3B8", "#64748B", "#64748B", "#3B82F6", "#1D4ED8"]
    bars = ax.barh(causes, vals, color=colors, height=0.58)
    ax.set_xlim(0, 82)
    ax.set_xlabel("응답 비율 (%)", fontsize=10, fontweight="bold")
    ax.set_title("대학생 미래 불안 원인 (10명 중 7명이 불안)", fontsize=11.5, fontweight="bold", color=COLOR_NAVY, pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for b, v in zip(bars, vals):
        ax.text(v + 1.5, b.get_y() + b.get_height() / 2, f"{v:.1f}%",
                va="center", fontsize=9.5, fontweight="bold", color=COLOR_NAVY)

    # Right: Burnout & Major Re-selection (Youth Survey & KRIVET GOMS)
    ax = axes[1]
    cats = ["번아웃: 업무 과중", "번아웃: 진로 불안", "적성기반 전공선택", "전공 재선택 희망"]
    vals2 = [18.4, 39.1, 37.9, 50.3]
    cols2 = ["#94A3B8", "#DC2626", "#64748B", "#2563EB"]
    bars2 = ax.bar(cats, vals2, color=cols2, width=0.52)
    ax.set_ylim(0, 62)
    ax.set_ylabel("비율 (%)", fontsize=10, fontweight="bold")
    ax.set_title("청년 번아웃 원인 1위 & 전공 불일치 실태", fontsize=11.5, fontweight="bold", color=COLOR_NAVY, pad=10)
    ax.tick_params(axis="x", labelsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for b, v in zip(bars2, vals2):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}%",
                ha="center", va="bottom", fontsize=10, fontweight="bold", color=COLOR_NAVY)

    plt.tight_layout(pad=1.6)
    out = os.path.join(FIG_DIR, "fig6_student_anxiety_and_career.png")
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    make_ab_test_charts()
    make_student_anxiety_chart()

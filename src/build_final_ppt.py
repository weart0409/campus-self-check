"""Build the revised 12-slide persuasion PPTX for [나만의 스토리] per user feedback."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = r"C:\Users\samsung\Desktop\final"
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_PPT = os.path.join(BASE_DIR, "outputs", "나만의_스토리_최종발표_PPT.pptx")
ROOT_PPT = os.path.join(BASE_DIR, "나만의_스토리_최종발표_PPT.pptx")

FONT = "Malgun Gothic"
NAVY = RGBColor(0x0F, 0x17, 0x2A)
BLUE = RGBColor(0x25, 0x63, 0xEB)
BLUE_DARK = RGBColor(0x1D, 0x4E, 0xD8)
BLUE_SOFT = RGBColor(0xEF, 0xF6, 0xFF)
BLUE_BORDER = RGBColor(0xBF, 0xDB, 0xFE)
TEAL = RGBColor(0x0D, 0x94, 0x88)
TEAL_SOFT = RGBColor(0xF0, 0xFD, 0xFA)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_SOFT = RGBColor(0xFF, 0xFB, 0xEB)
RED = RGBColor(0xDC, 0x26, 0x26)
RED_SOFT = RGBColor(0xFE, 0xF2, 0xF2)
SLATE_BG = RGBColor(0xF8, 0xFA, 0xFC)
BORDER = RGBColor(0xE2, 0xE8, 0xF0)
TEXT = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x64, 0x74, 0x8B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color=WHITE, border_color=None, border_pt=1.0, rounded=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            sh.adjustments[0] = 0.04
        except Exception:
            pass
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if border_color:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    return sh


def add_text(slide, x, y, w, h, text, size=14, bold=False, color=TEXT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=13, color=TEXT, lead_color=NAVY, space_after=6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.2
        if lead:
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = lead_color
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT
        r2.font.size = Pt(size)
        r2.font.bold = False
        r2.font.color.rgb = color
    return tb


def add_header(slide, badge_text, title_text, slide_num, total=13, dark=False, title_size=20.5):
    add_rect(slide, 0, 0, 13.333, 0.08, fill_color=BLUE, rounded=False)
    badge_bg = RGBColor(0x1E, 0x3A, 0x8A) if dark else BLUE_SOFT
    badge_fg = WHITE if dark else BLUE_DARK
    pill = add_rect(slide, 0.55, 0.26, 4.3, 0.34, fill_color=badge_bg, border_color=None if dark else BLUE_BORDER)
    tf = pill.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = badge_text
    r.font.name = FONT
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = badge_fg

    title_color = WHITE if dark else NAVY
    add_text(slide, 0.55, 0.66, 12.23, 0.65, title_text, size=title_size, bold=True, color=title_color)

    num_color = RGBColor(0x94, 0xA3, 0xB8) if dark else MUTED
    add_text(slide, 11.8, 0.28, 0.98, 0.3, f"{slide_num} / {total}", size=10.5, bold=True, color=num_color, align=PP_ALIGN.RIGHT)


def add_footer(slide, method_text, dark=False):
    line_col = RGBColor(0x33, 0x41, 0x55) if dark else BORDER
    add_rect(slide, 0.55, 7.03, 12.23, 0.015, fill_color=line_col, rounded=False)
    fg = RGBColor(0x94, 0xA3, 0xB8) if dark else MUTED
    add_text(slide, 0.55, 7.08, 12.23, 0.32, method_text, size=9, bold=False, color=fg)


def set_notes(slide, text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Cover (Updated title formula & middle quote)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY)
    add_rect(s1, 0, 0, 0.22, 7.5, fill_color=BLUE, rounded=False)
    add_rect(s1, 0.85, 1.3, 3.3, 0.38, fill_color=RGBColor(0x1E, 0x3A, 0x8A))
    add_text(s1, 0.85, 1.3, 3.3, 0.38, "데이터리터러시 교과목 기말 프로젝트", size=12, bold=True,
             color=RGBColor(0xBF, 0xDB, 0xFE), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_text(s1, 0.85, 1.98, 11.5, 1.1, "[나만의 스토리]", size=46, bold=True, color=WHITE)
    add_text(s1, 0.85, 3.05, 11.5, 0.65, "나만의 심리상담지 + 학교생활 = 나만의 스토리", size=25, bold=True, color=RGBColor(0x60, 0xA5, 0xFA))

    add_rect(s1, 0.85, 4.02, 11.2, 0.95, fill_color=RGBColor(0x1E, 0x29, 0x3B), border_color=RGBColor(0x33, 0x41, 0x55))
    add_text(s1, 1.1, 4.02, 10.7, 0.95,
             "“지금의 나에게, 앞으로의 나에게 줄 선물.  나만의 자기이해 보고서”",
             size=17, bold=True, color=RGBColor(0xE2, 0xE8, 0xF0), valign=MSO_ANCHOR.MIDDLE)

    add_text(s1, 0.85, 5.65, 9.0, 0.8,
             "202306273  심리학과 김영은\nWorld Happiness Report(2019~2025) · 웹 A/B 테스트 실증 · 4-2학기 리캡 웹앱",
             size=13.5, bold=False, color=RGBColor(0x94, 0xA3, 0xB8))

    steps = ["1. 행복도 데이터", "2. 선택 자유 예측", "3. 대학생 미래불안", "4. 웹 A/B 테스트", "5. 나만의 스토리"]
    for i, st in enumerate(steps):
        bx = 0.85 + i * 2.35
        add_rect(s1, bx, 6.65, 2.2, 0.4, fill_color=RGBColor(0x17, 0x25, 0x54), border_color=BLUE)
        add_text(s1, bx, 6.65, 2.2, 0.4, st, size=10.5, bold=True, color=RGBColor(0x93, 0xC5, 0xFD),
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    set_notes(s1, "안녕하세요, 심리학과 202306273 김영은입니다. 지금의 나에게, 그리고 앞으로의 나에게 줄 선물, 나만의 심리상담지+학교생활=나만의 스토리 발표를 시작하겠습니다.")

    # =========================================================================
    # SLIDE 2: Opening Video (Removed web experiment URL at bottom)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_bg(s2, SLATE_BG)
    add_header(s2, "01 · 오프닝 영상 & 기획 의도", "“우리는 어떤 사람인가?”, “어떻게 나답게 살아갈 수 있을까?”", 2)

    add_rect(s2, 0.55, 1.48, 7.2, 5.3, fill_color=WHITE, border_color=BORDER)
    add_text(s2, 0.85, 1.72, 6.6, 0.4, "영상 요약 — 왜 [나만의 스토리]인가?", size=16, bold=True, color=BLUE_DARK)
    add_rect(s2, 0.85, 2.22, 6.6, 1.15, fill_color=BLUE_SOFT, border_color=BLUE_BORDER)
    add_text(s2, 1.05, 2.32, 6.2, 0.95,
             "“우리는 어떤 사람인가?”, “어떻게 나답게 살아갈 수 있을까?”\n변해가는 시대 속에서 중요한 것은 나만의 경험과 스토리, 그리고 나를 아는 것입니다.",
             size=13.5, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE)
    add_bullets(s2, 0.85, 3.55, 6.6, 3.0, [
        ("• 기존 정보의 한계:", "취업 꿀팁이나 심리검사 결과지 같은 정보성 자료를 아무리 들여다봐도 이를 자신의 삶과 연결하기는 쉽지 않습니다."),
        ("• 프로그램 고안:", "대학 생활 속 경험들을 기록하고 연결하여, 스스로를 더 잘 이해할 수 있는 프로그램을 고안했습니다."),
        ("• 핵심 가치:", "단순 정보 제공이 아닌, 나의 학교생활을 바탕으로 나만의 성장 과정과 강점, 가치관을 발견하는 나만의 심리검사 결과지, [나만의 스토리]입니다."),
    ], size=13, space_after=10)

    add_rect(s2, 8.0, 1.48, 4.78, 5.3, fill_color=NAVY, border_color=BLUE)
    add_text(s2, 8.3, 1.85, 4.2, 0.4, "오프닝 영상 HTML 페이지", size=16, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
    add_rect(s2, 8.3, 2.45, 4.18, 3.9, fill_color=RGBColor(0x1E, 0x29, 0x3B), border_color=RGBColor(0x47, 0x55, 0x69))
    add_text(s2, 8.45, 3.85, 3.9, 1.1, "🎬 영상 HTML 페이지 삽입 영역\nHTML : (첨부예정)", size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    add_footer(s2, "발표 오프닝 | 영상 HTML 페이지 연계 및 서비스 핵심 질문 제시")
    set_notes(s2, "먼저 짧은 영상으로 시작하겠습니다. 취업 꿀팁이나 심리검사 결과지를 아무리 봐도 내 삶과 연결하기는 어렵습니다. 그래서 대학 생활 속 경험들을 기록하고 연결해 나를 알아가는 [나만의 스토리]를 고안했습니다.")

    # =========================================================================
    # SLIDE 3: Problem 1 — WHR Data Starting Point (Percentile chart only, 102nd emphasized)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_bg(s3, WHITE)
    add_header(s3, "문제제기 1 (WHR 데이터: 출발점)", "우리가 행복하지 않은 이유는 '삶의 선택 자유'입니다. (하위 30.1%)", 3)

    # Left: Only Global Percentile chart
    add_rect(s3, 0.55, 1.42, 7.75, 4.35, fill_color=WHITE, border_color=BORDER)
    s3.shapes.add_picture(os.path.join(FIG_DIR, "fig1_korea_percentile_only.png"), Inches(0.68), Inches(1.52), width=Inches(7.5))

    # Right Top: Dataset Summary + Autonomy definition + High-income Top 25%
    add_rect(s3, 8.5, 1.42, 4.28, 2.25, fill_color=BLUE_SOFT, border_color=BLUE_BORDER)
    add_text(s3, 8.7, 1.5, 3.9, 0.28, "‘개인의 자율감’ 정의 & WHR 데이터셋 요약", size=11.5, bold=True, color=BLUE_DARK)
    add_text(s3, 8.7, 1.81, 3.9, 1.82,
             "• 개인의 자율감(삶의 선택 자유): 개인이 자신의 삶의 방식과 진로를 외부 압력이 아닌 스스로 선택·통제할 수 있다고 느끼는 주관적 자유도\n"
             "• WHR(2019~2025): 145개국·N=1,013 패널, 6대 요인 분해\n"
             "• 고소득 상위 25%(37개국): GDP(p=0.0987), 건강수명(p=0.6367)은 행복과 통계적 무관",
             size=10.1, bold=False, color=NAVY)

    # Right Bottom: Strong emphasis on Korea 102nd place
    add_rect(s3, 8.5, 3.78, 4.28, 1.99, fill_color=RED_SOFT, border_color=RED, border_pt=1.8)
    add_text(s3, 8.7, 3.87, 3.9, 0.28, "한국의 '삶의 선택 자유' 순위", size=12, bold=True, color=RED)
    add_text(s3, 8.7, 4.18, 3.9, 0.62, "전체 102위 / 145개국 (하위 30.1%)", size=18.5, bold=True, color=RED)
    add_text(s3, 8.7, 4.84, 3.9, 0.85,
             "• 고소득국 내 행복 상관관계 1위 변수: 삶의 선택 자유 (r = 0.6491)\n• 한국은 GDP 24위·건강수명 6위지만 선택 자유는 102위 → 종합 행복 67위(6.040점)",
             size=10.3, bold=False, color=NAVY)

    # Bottom Insight (Exact user wording)
    add_rect(s3, 0.55, 5.92, 12.23, 0.95, fill_color=NAVY)
    add_text(s3, 0.8, 6.02, 11.7, 0.75,
             "인사이트: “한국인은 왜 행복하지 않을까요?”  지금 우리의 행복을 가로막는 병목은 ‘내가 원하는 삶을 주체적으로 선택하는 자유’의 결핍입니다.",
             size=14, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE)

    add_footer(s3, "방법론 주석 | 출처: World Happiness Report (2019~2025, Kaggle) · 표본: 2025년 N=145개국 (고소득 상위 25% 37개국) · 지표: 6대 요인 글로벌 백분위 점수")
    set_notes(s3, "출발점은 세계 행복 보고서 데이터입니다. 고소득 상위 25% 국가 안에서는 GDP와 건강수명이 행복과 무관해집니다. 한국은 건강수명 6위, GDP 24위지만, 정작 삶의 선택 자유는 145개국 중 102위로 하위 30.1%입니다. 한국인은 왜 행복하지 않을까요? 원하는 삶을 주체적으로 선택하는 자유의 결핍이 병목입니다.")

    # =========================================================================
    # SLIDE 4: Prediction Model & What-If Simulation (Larger 2-panel chart on top)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_bg(s4, WHITE)
    add_header(s4, "02 · 예측 모델 & 시뮬레이션 (선택 자유 중심)", "‘삶의 선택 자유’ 단독 개선만으로도 한국 행복 순위는 67위 → 47위(+20단계) 도약", 4)

    # Top: Full-width enlarged 2-panel chart
    add_rect(s4, 0.55, 1.38, 12.23, 3.78, fill_color=WHITE, border_color=BORDER)
    s4.shapes.add_picture(os.path.join(FIG_DIR, "fig4_freedom_only_simulation.png"), Inches(0.92), Inches(1.44), height=Inches(3.64))

    # Bottom Left: Model Summary & Compact Simulation numbers
    add_rect(s4, 0.55, 5.26, 6.2, 1.62, fill_color=SLATE_BG, border_color=BORDER)
    add_text(s4, 0.78, 5.34, 5.8, 0.28, "예측 모델 검증 & 선택 자유 시뮬레이션 요약", size=11.5, bold=True, color=BLUE_DARK)
    add_text(s4, 0.78, 5.65, 5.8, 1.15,
             "• 랜덤포레스트 CV R² = 0.885 (N=1,013) · OLS 선택 자유 β = 0.286 (B=1.806, p=1.32e-10)\n"
             "• 대조군(GDP +10%): 6.133점(+0.093 → 61위, +6단계)\n"
             "• 선택 자유 → 글로벌 평균(0.883): 6.145점(+0.105 → 59위, +8단계)\n"
             "• 선택 자유 → 상위 25%(1.015): 6.383점(+0.343 → 47위, +20단계)",
             size=10.5, bold=False, color=TEXT)

    # Bottom Right: Insight
    add_rect(s4, 6.95, 5.26, 5.83, 1.62, fill_color=TEAL_SOFT, border_color=TEAL)
    add_text(s4, 7.18, 5.34, 5.4, 0.28, "핵심 인사이트", size=11.5, bold=True, color=TEAL)
    add_text(s4, 7.18, 5.66, 5.4, 1.12,
             "GDP가 10% 성장해도 순위는 +6단계(61위)에 그치지만, ‘삶의 선택 자유’만 상위 25% 수준으로 높여도 GDP 성장 효과의 약 3.7배 점수(+0.343점)가 상승하며 세계 47위(+20단계)로 도약합니다.",
             size=11.5, bold=True, color=NAVY)

    add_footer(s4, "방법론 주석 | 모델: 2025년 단면 OLS(N=145) & 2019~2025 패널 5-Fold CV(N=1,013) · 한계: 타 변수 고정 가정 기반 선형 시뮬레이션")
    set_notes(s4, "그렇다면 삶의 선택 자유만 개선해도 한국 순위는 얼마나 바뀔까요? 예측 모델 시뮬레이션 결과, GDP 10% 성장 시 6단계 오르는 데 그치지만, 삶의 선택 자유를 상위 25% 수준으로 높이면 단독으로도 67위에서 47위까지 20단계 도약합니다.")

    # =========================================================================
    # SLIDE 5: Problem 2 — College Students Future Anxiety (Opensurvey 2025 ONLY + Bridge to Problem 1)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_bg(s5, SLATE_BG)
    add_header(s5, "문제제기 2 (SO WHAT? 대학생 타겟: 미래불안)", "대학생 10명 중 7명이 미래 불안 — 원인은 ‘선택 자유의 결핍’에서 온 진로 막막함", 5)

    # Left: Opensurvey 2025 only chart
    add_rect(s5, 0.55, 1.42, 7.65, 4.35, fill_color=WHITE, border_color=BORDER)
    s5.shapes.add_picture(os.path.join(FIG_DIR, "fig6_opensurvey_only.png"), Inches(0.68), Inches(1.52), width=Inches(7.4))

    # Right Top: Connection to Problem 1
    add_rect(s5, 8.4, 1.42, 4.38, 2.25, fill_color=NAVY, border_color=BLUE)
    add_text(s5, 8.62, 1.54, 3.95, 0.32, "문제제기 1 → 대학생 타겟 연결", size=12, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
    add_text(s5, 8.62, 1.92, 3.95, 1.65,
             "지금 우리의 행복을 가로막는 병목은 ‘내가 원하는 삶을 주체적으로 선택하는 자유’의 결핍입니다.\n\n"
             "결국 대학생들이 겪는 67.1%의 진로 불안 역시, 나만의 기준(자기이해) 없이 외부 스펙 기준에 쫓기며 삶의 선택 자유를 잃어버린 데서 비롯됩니다.",
             size=11.2, bold=False, color=WHITE)

    # Right Bottom: Opensurvey 2025 key stats
    add_rect(s5, 8.4, 3.82, 4.38, 1.95, fill_color=WHITE, border_color=BLUE_BORDER)
    add_text(s5, 8.62, 3.92, 3.95, 0.3, "오픈서베이 2025 핵심 통계 요약", size=12, bold=True, color=BLUE_DARK)
    add_text(s5, 8.62, 4.26, 3.95, 1.4,
             "• 대학생들은 행복의 조건으로 ‘경제력’을 중시하면서도, 10명 중 약 7명이 미래 불안을 겪고 있습니다.\n"
             "• 불안 1·2위: 불확실한 진로/일자리(67.1%), 미래 소득(54.7%)\n"
             "• 사회 구조적 확장: 자산 형성(43.5%), 주거(34.4%), AI·기술 변화(25.8%), 노후·사회 변화(23.0%)",
             size=10.8, bold=False, color=TEXT)

    # Bottom 수치 해석 (Updated per user feedback)
    add_rect(s5, 0.55, 5.92, 12.23, 0.95, fill_color=WHITE, border_color=BORDER)
    add_text(s5, 0.8, 6.02, 11.7, 0.75,
             "수치 해석: 불확실한 진로 및 일자리 불안(67.1%)이 가장 큰 것에 주목한다. 이는 앞서 말한 ‘개인의 자율감’을 높이는 방향에서 결국 대학생들이 겪는 67.1%의 진로 불안과 연결해 해결해야 함을 시사한다.",
             size=12.5, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE)

    add_footer(s5, "출처: 오픈서베이 『대학생 트렌드 리포트 2025』")
    set_notes(s5, "앞선 문제제기 1과 연결해 보면, 대학생 10명 중 7명이 미래 불안을 겪고 있으며 1위 원인은 불확실한 진로(67.1%)입니다. 결국 나만의 기준 없이 남들의 기준에 맞추느라 삶의 선택 자유를 잃었기 때문입니다.")

    # =========================================================================
    # SLIDE 6: Academic Literature on Solving Freedom & Future Anxiety (Larger fonts)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_bg(s6, WHITE)
    add_header(s6, "04 · 해결을 위한 학술 근거", "심리학 논문 기반 삶의 선택 자유·미래 불안을 어떻게 해결해야 하는가?", 6, title_size=19.5)

    acad = [
        ("학술 근거 ① 자기개념 명확성", "Campbell et al. (1996)",
         "자신에 대한 신념이 명확하고 내적으로 일관될수록 만성적 자기 회의와 의사결정 어려움이 줄어듭니다.\n\n→ 스스로를 구체적으로 알지 못하면 개인의 자율감이 감소합니다.",
         BLUE_SOFT, BLUE_BORDER, BLUE_DARK),
        ("학술 근거 ② 진로결정 자율성", "최윤정·구본정(2010) / 김도연·조용래(2024)",
         "국내 대학생 대상 연구에서도 타인의 시선이나 외적 기준이 아닌 ‘자기개념 명확성’과 ‘진로결정 자율성’이 진로결정 수준과 진로적응성을 가르는 핵심 변인임이 확인됩니다.",
         TEAL_SOFT, TEAL, TEAL),
        ("학술 근거 ③ 통합 피드백 효과", "Poston & Hanson (2010) 메타분석",
         "17개 연구(N=1,496) 종합 결과, 단순 점수 통보가 아니라 개인화·통합 피드백으로 전달할 때 치료적 효과(d=0.423)와 상담 몰입·동맹(d=1.117, 대조군 66% 상회)이 나타납니다.",
         RGBColor(0xEE, 0xF2, 0xFF), RGBColor(0x63, 0x66, 0xF1), RGBColor(0x43, 0x38, 0xCA)),
    ]
    for i, (t1, t2, desc, bgc, bdc, tc) in enumerate(acad):
        ax = 0.55 + i * 4.18
        add_rect(s6, ax, 1.48, 3.92, 4.15, fill_color=bgc, border_color=bdc, border_pt=1.5)
        add_text(s6, ax + 0.2, 1.66, 3.52, 0.38, t1, size=14.5, bold=True, color=tc)
        add_text(s6, ax + 0.2, 2.08, 3.52, 0.36, t2, size=11.5, bold=True, color=NAVY)
        add_text(s6, ax + 0.2, 2.55, 3.52, 2.9, desc, size=13.2, bold=False, color=TEXT)

    # Bottom: Core implication box
    add_rect(s6, 0.55, 5.82, 12.23, 1.02, fill_color=NAVY, border_color=BLUE)
    add_text(s6, 0.85, 5.82, 11.6, 1.02,
             "결론 시사점: 대학생 삶의 선택 자유와 미래불안 개입을 위해서, 무엇보다 ‘자기이해’가 중요하다는 것을 시사한다.",
             size=15.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_footer(s6, "학술 출처: Campbell et al. (1996) · 최윤정·구본정(2010) · 김도연·조용래(2024) · Poston & Hanson (2010, N=1,496 메타분석)")
    set_notes(s6, "그렇다면 심리학 논문을 기반으로 삶의 선택 자유와 미래 불안을 어떻게 해결해야 할까요? 선행연구들은 자기개념 명확성과 개인화된 통합 피드백이 핵심임을 보여주며, 이는 대학생 미래불안 개입을 위해 자기이해가 필수적임을 시사합니다.")

    # =========================================================================
    # SLIDE 7: Current Methodology & Campus Bottleneck (New Slide)
    # =========================================================================
    s7_new = prs.slides.add_slide(blank)
    set_bg(s7_new, SLATE_BG)
    add_header(s7_new, "05 · 현재의 방법론 & 현장 병목", "지금의 자기이해 방법론, 진로: 학생역량 시스템 / 효원상담원 / 대학생들의 준비", 7, title_size=18.5)

    curr_cards = [
        ("① 효원상담원 심리검사지 현황",
         "종이 결과지 · 일반화된 해석의 한계",
         "• 각 검사 결과에 대한 통계표들을 학생 스스로 분석하기 어렵고, 일반화된 해석 검사지에 그칩니다.\n\n"
         "• 검사 결과지를 받고 나서 ‘종이’ 형태이므로 아카이빙의 문제가 있으며, 내 삶에 맞춘 개인화된 결과지를 받을 수 없습니다.",
         BLUE_SOFT, BLUE_BORDER, BLUE_DARK),
        ("② 학생역량 & 학생지원 시스템",
         "수기 입력의 번거로움",
         "• 학생역량지원시스템 비교과를 기록할 수 있는 사이트가 운영되고 있으나,\n\n"
         "• 활동 내역을 학생이 개별적으로 직접 기입해야 하는 번거로움이 있어 지속적인 자기이해 아카이빙으로 이어지기 어렵습니다.",
         AMBER_SOFT, AMBER, AMBER),
        ("③ 대학생들의 진로·취업 준비 실태",
         "외부 정보 + 커뮤니티 경험담 의존",
         "• 채용·기업 정보 앱이나 사이트 활용 비율이 48.9%로 가장 높고, 인터넷 커뮤니티 36.6%, 대학생 커뮤니티·앱과 채용 광고 각 33.6%, 학교 온라인 진로·취업 사이트는 29.0%에 그칩니다.\n\n"
         "• 공식 채용 정보와 동료·커뮤니티 경험담을 함께 탐색하며 불안에 대응합니다.",
         TEAL_SOFT, TEAL, TEAL),
    ]
    for i, (t1, t2, desc, bgc, bdc, tc) in enumerate(curr_cards):
        cx = 0.55 + i * 4.18
        add_rect(s7_new, cx, 1.48, 3.92, 3.2, fill_color=WHITE, border_color=bdc, border_pt=1.4)
        add_rect(s7_new, cx, 1.48, 3.92, 0.78, fill_color=bgc, border_color=bdc)
        add_text(s7_new, cx + 0.18, 1.54, 3.56, 0.34, t1, size=13, bold=True, color=tc)
        add_text(s7_new, cx + 0.18, 1.88, 3.56, 0.3, t2, size=10.8, bold=True, color=NAVY)
        add_text(s7_new, cx + 0.18, 2.38, 3.56, 2.2, desc, size=11.0, bold=False, color=TEXT)

    # Bottom: Delivery bottleneck & Solution direction (Preserved from previous P6)
    add_rect(s7_new, 0.55, 4.86, 12.23, 1.98, fill_color=NAVY, border_color=BLUE)
    add_text(s7_new, 0.85, 4.98, 11.6, 0.34, "진단: 왜 기존 시스템은 자기이해와 행동 변화로 이어지지 않는가?", size=14, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
    add_bullets(s7_new, 0.85, 5.4, 11.6, 1.35, [
        ("• 전달 방식의 한계:", "한 장의 표준화된 결과지로는 나에게 대입하기 힘들며, 4년치를 취업 직전에 한 번에 회고해야 합니다. 문제는 검사의 유무가 아니라 스펙 숙제처럼 던져주는 전달 방식입니다."),
        ("• 해결 방향:", "내 경험(학교생활)을 바탕으로 가시적으로 연계해 주면 대학생의 행동이 달라질까? → 직접 웹 A/B 테스트로 검증했습니다."),
    ], size=12.2, color=RGBColor(0xE2, 0xE8, 0xF0), lead_color=RGBColor(0x60, 0xA5, 0xFA), space_after=8)

    add_footer(s7_new, "현황 출처: 부산대 효원상담원·학생역량지원시스템 운영 현황 · 대학생 진로·취업 채널 활용 통계 (48.9% / 36.6% / 33.6% / 29.0%)")
    set_notes(s7_new, "현재 교내에서도 효원상담원 심리검사와 학생역량시스템이 운영되지만, 종이 결과지와 개별 입력의 번거로움 때문에 학생들은 결국 외부 앱(48.9%)과 커뮤니티(36.6%)에 의존합니다. 문제는 검사의 유무가 아니라 전달 방식입니다.")

    # =========================================================================
    # SLIDE 8: A/B Test Design & Actual Screens (Updated A/B labels, removed bottom captions)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    set_bg(s7, SLATE_BG)
    add_header(s7, "06 · A/B 테스트 설계 및 실제 웹 화면", "기존 정보성 검사 결과지(A) vs 개인 경험 교차 아카이빙(B) 무작위 배정", 8)

    add_rect(s7, 0.55, 1.42, 5.95, 5.42, fill_color=WHITE, border_color=BORDER)
    add_rect(s7, 0.75, 1.56, 5.55, 0.64, fill_color=RGBColor(0xF1, 0xF5, 0xF9), border_color=BORDER)
    add_text(s7, 0.88, 1.56, 5.3, 0.64, "A안 — 기존의 취업 및 성격유형에 대한 정보성 검사 결과지", size=12.2, bold=True, color=MUTED, valign=MSO_ANCHOR.MIDDLE)
    s7.shapes.add_picture(os.path.join(DATA_DIR, "ABTESTB안.png"), Inches(1.42), Inches(2.3), height=Inches(4.42))

    add_rect(s7, 6.83, 1.42, 5.95, 5.42, fill_color=WHITE, border_color=BLUE, border_pt=1.8)
    add_rect(s7, 7.03, 1.56, 5.55, 0.64, fill_color=BLUE_SOFT, border_color=BLUE_BORDER)
    add_text(s7, 7.16, 1.56, 5.3, 0.64, "B안 — 개인 경험 기반 및 여러 성격유형 검사 결과를 종합하고 경험으로 교차 아카이빙한 것", size=11.0, bold=True, color=BLUE_DARK, valign=MSO_ANCHOR.MIDDLE)
    s7.shapes.add_picture(os.path.join(DATA_DIR, "ABTESTA안.png"), Inches(7.7), Inches(2.3), height=Inches(4.42))

    add_footer(s7, "실험 설계 | GitHub Pages + Google Sheets 실시간 로그 · JS 50:50 무작위 배정(localStorage 고정) · 측정: 노출 대비 클릭률(CTR), 체류시간, 1~7점 자율성 도움 점수")
    set_notes(s7, "직접 웹페이지를 제작해 50대 50 무작위 배정 A/B 테스트를 진행했습니다. A안은 기존의 취업 및 성격유형 정보성 결과지이고, B안은 개인 경험과 여러 성격유형 검사 결과를 종합해 교차 아카이빙한 화면입니다.")

    # =========================================================================
    # SLIDE 8: A/B Test Results (Maintained)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    set_bg(s8, WHITE)
    add_header(s8, "07 · A/B 테스트 실증 결과", "B안은 클릭률 +21.8%p 상승(81.8%), 모바일 100% 전환, 체류시간 중앙값 1.8배 기록", 9)

    add_rect(s8, 0.55, 1.4, 12.23, 3.65, fill_color=WHITE, border_color=BORDER)
    s8.shapes.add_picture(os.path.join(FIG_DIR, "fig5_ab_test_results_real.png"), Inches(0.85), Inches(1.48), width=Inches(11.6))

    add_rect(s8, 0.55, 5.18, 6.5, 1.7, fill_color=BLUE_SOFT, border_color=BLUE_BORDER)
    add_text(s8, 0.78, 5.28, 6.1, 0.3, "수치 해석 (표시값 → 비교 → 드라이버 → 의사결정)", size=12, bold=True, color=BLUE_DARK)
    add_bullets(s8, 0.78, 5.62, 6.1, 1.2, [
        ("• CTR 격차:", "B안 81.8%(9/11건) vs A안 60.0%(6/10건) → +21.8%p 높은 행동 전환."),
        ("• 경험 안정성:", "B안 자율성 5.89점(최소 4점) vs A안 5.00점(최소 3점) → +0.89점 우위."),
        ("• 모바일 UX:", "B안 모바일 CTR 100%(6/6건) 달성 및 체류 중앙값 B 24.69초 > A 13.56초."),
    ], size=11, space_after=3)

    add_rect(s8, 7.25, 5.18, 5.53, 1.7, fill_color=AMBER_SOFT, border_color=AMBER)
    add_text(s8, 7.48, 5.28, 5.1, 0.3, "비판적 검증 (이상치·확증편향 점검)", size=12, bold=True, color=AMBER)
    add_bullets(s8, 7.48, 5.62, 5.1, 1.2, [
        ("• 평균의 함정 제거:", "A안 평균 체류(115.93초)는 623초 단일 이상치 착시이며, A안 데스크톱 평균은 1.94초로 빠른 이탈 발생."),
        ("• 표본 한계 명시:", "총 21건 파일럿 샘플(미클릭=0/공란 처리)이므로, 통계적 확증을 위한 추가 수집이 필요하나 B안 확장 타당성 확인."),
    ], size=10.8, space_after=3)

    add_footer(s8, "방법론 주석 | 기간: 실시간 수집 로그 · 표본: 총 21세션(A=10, B=11; 클릭 A=6, B=9) · 필터: dwell_ms/score 공란은 미클릭 처리 · 한계: 소규모 파일럿 표본")
    set_notes(s8, "총 21건 세션을 분석한 결과 B안은 클릭률 81.8%, 자율성 점수 5.89점, 모바일 전환율 100%, 체류시간 중앙값 24.69초로 모든 지표에서 A안을 앞섰습니다.")

    # =========================================================================
    # SLIDE 9: Transition Question & Kim Young-eun 4-2 Recap Web App (Linked to pnu_semester_recap_2026_2-v3.html)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_bg(s9, NAVY)
    add_header(s9, "08 · 서비스 전환 & 실제 데이터 구현", "“학생들이 손 하나 까딱 안 해도 B안 같은 결과지를 매 학기 받아볼 수 있다면?”", 10, dark=True)

    add_rect(s9, 0.55, 1.5, 6.8, 5.25, fill_color=RGBColor(0x1E, 0x29, 0x3B), border_color=RGBColor(0x33, 0x41, 0x55))
    add_text(s9, 0.85, 1.72, 6.2, 0.38, "왜 기존 대학 포트폴리오는 실패했는가?", size=15.5, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
    add_bullets(s9, 0.85, 2.25, 6.2, 4.3, [
        ("• 내러티브 정체성 (McAdams & McLean, 2013):",
         "사람은 추상적 성격 점수(예: TCI 백분위)만 본다고 정체성이 확립되지 않으며, 과거 에피소드와 내면 성향을 인과적으로 엮어 '삶의 이야기'로 재구성할 때 통일성을 얻습니다."),
        ("• 개별기술적 개념도 (Goodyear et al., 2005):",
         "차원 점수 나열이 아닌 요소 간 연결망을 공간적으로 배치하는 개념도 방법론이 필요합니다."),
        ("• 인지적 허들 제거:",
         "기존 포트폴리오는 고난도의 '서사 통합 작업'을 학생에게 백지 줄글(자소서 숙제)로 떠넘겼습니다. 우리 웹앱은 심리 척도와 수업 과제를 시냅스 선으로 자동 매핑합니다."),
    ], size=12, color=RGBColor(0xE2, 0xE8, 0xF0), lead_color=RGBColor(0x60, 0xA5, 0xFA), space_after=10)

    # Right: Interactive HTML link card for pnu_semester_recap_2026_2-v3.html
    add_rect(s9, 7.6, 1.5, 5.18, 5.25, fill_color=RGBColor(0x17, 0x25, 0x54), border_color=BLUE, border_pt=1.8)
    add_text(s9, 7.9, 1.78, 4.6, 0.4, "실제 ‘김영은’ 데이터 기반 구현", size=16, bold=True, color=WHITE)
    add_text(s9, 7.9, 2.22, 4.6, 0.5, "2026-2학기 PNU 리캡(Recap) 웹앱", size=19.5, bold=True, color=RGBColor(0x60, 0xA5, 0xFA))

    # Clickable hyperlink button to open local HTML file directly during presentation
    btn = add_rect(s9, 7.9, 2.95, 4.58, 1.55, fill_color=BLUE, border_color=RGBColor(0x93, 0xC5, 0xFD), border_pt=1.5)
    tf_b = btn.text_frame
    tf_b.word_wrap = True
    tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_b = tf_b.paragraphs[0]
    p_b.alignment = PP_ALIGN.CENTER
    r_b = p_b.add_run()
    r_b.text = "🌐 클릭하여 실제 HTML 리캡 웹앱 열기\npnu_semester_recap_2026_2-v3.html"
    r_b.font.name = FONT
    r_b.font.size = Pt(14)
    r_b.font.bold = True
    r_b.font.color.rgb = WHITE
    btn.click_action.hyperlink.address = "pnu_semester_recap_2026_2-v3.html"

    add_text(s9, 7.9, 4.68, 4.58, 0.45,
             "경로: C:\\Users\\samsung\\Desktop\\final\\pnu_semester_recap_2026_2-v3.html",
             size=9.5, bold=False, color=RGBColor(0x93, 0xC5, 0xFD), align=PP_ALIGN.CENTER)

    add_text(s9, 7.9, 5.32, 4.58, 1.15,
             "“지금 12월인데 학교만 열심히 다닌 것 같은데,\n실제로는 엄청 열심히 무언가 한 것 같음.\n우리가 발견하지 못했던 거 아닐까?”",
             size=12, bold=True, color=RGBColor(0xBF, 0xDB, 0xFE), align=PP_ALIGN.CENTER)

    add_footer(s9, "이론 근거: McAdams & McLean (2013), Goodyear et al. (2005) | 연결 파일: pnu_semester_recap_2026_2-v3.html (슬라이드쇼 클릭 시 바로 실행)", dark=True)
    set_notes(s9, "그렇다면 학생들이 손 하나 까딱 안 해도 B안 같은 결과지를 매 학기 받아볼 수 있다면 어떨까요? 실제 저의 2026-2학기 데이터로 구현한 리캡 웹앱(pnu_semester_recap_2026_2-v3.html)으로 들어가 보겠습니다.")

    # =========================================================================
    # SLIDE 10: Core Academic Foundations of Our Mindmap & A/B Design
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    set_bg(s10, SLATE_BG)
    add_header(s10, "09 · 서비스 설계의 핵심 학술 근거", "통합 피드백(Poston & Hanson) × 내러티브 정체성(McLean) × 개념도 매핑(Goodyear)", 11)

    acad10 = [
        ("① 심리평가 메타분석 — Poston & Hanson (2010)",
         "17개 연구(N=1,496) 종합 · A/B 테스트 설계의 가장 강력한 근거",
         "• 단순 점수 통보가 아닌 개인화·통합 피드백으로 전달할 때 유의미한 치료적 효과(d = 0.423)가 나타납니다.\n\n"
         "• 특히 상담 과정 몰입 및 동맹 형성에서 매우 큰 효과 크기(d = 1.117, 실험군의 66%가 대조군 상회)를 증명했습니다.\n\n"
         "• 교내 심리검사가 방치되는 이유는 검사 자체의 한계가 아니라 ‘단발성 진단표(A안)’라는 전달 방식 때문입니다.",
         BLUE, BLUE_SOFT),
        ("② 내러티브 정체성 이론 — McLean (2013)",
         "점수 나열이 아닌 ‘삶의 이야기’ 재구성",
         "• 사람은 추상적인 성격 점수(예: TCI 백분위)만 본다고 정체성이 확립되지 않습니다.\n\n"
         "• 과거의 구체적 에피소드(학교생활·과제)와 내면 성향을 인과적으로 엮어 ‘삶의 이야기’로 재구성할 때 비로소 삶의 통일성(Unity)과 방향성을 얻습니다.",
         TEAL, TEAL_SOFT),
        ("③ 개별기술적 개념도 — Goodyear et al. (2005)",
         "인지적 허들을 없앤 자동 시냅스 매핑",
         "• 개인이 자신과 세계를 해석하는 고유한 인지 구조를 포착하기 위해 차원 점수 나열이 아닌 요소 간 연결망을 공간적으로 배치하는 개념도(Ideographic Concept Mapping) 방법론을 제시했습니다.\n\n"
         "• 기존 대학 포트폴리오가 실패한 이유는 이 고난도의 ‘서사 통합 작업’을 백지 줄글(자소서 숙제)로 떠넘겼기 때문이며, 우리의 마인드맵은 심리 척도와 실제 수업 과제를 시냅스 선으로 자동 매핑해 인지적 허들을 없앤 장치입니다.",
         RGBColor(0x4F, 0x46, 0xE5), RGBColor(0xEE, 0xF2, 0xFF)),
    ]
    for i, (title, sub, body, col, bgc) in enumerate(acad10):
        tx = 0.55 + i * 4.18
        add_rect(s10, tx, 1.48, 3.92, 4.55, fill_color=WHITE, border_color=col, border_pt=1.5)
        add_rect(s10, tx, 1.48, 3.92, 0.96, fill_color=bgc, border_color=col)
        add_text(s10, tx + 0.16, 1.54, 3.6, 0.36, title, size=11.3, bold=True, color=col)
        add_text(s10, tx + 0.16, 1.94, 3.6, 0.44, sub, size=10.3, bold=True, color=NAVY)
        add_text(s10, tx + 0.18, 2.55, 3.56, 3.35, body, size=11.0, bold=False, color=TEXT)

    add_rect(s10, 0.55, 6.18, 12.23, 0.7, fill_color=NAVY)
    add_text(s10, 0.8, 6.18, 11.7, 0.7,
             "결론: [개인화 통합 피드백(d=1.117)] + [내러티브 정체성] + [자동 개념도 매핑] → 인지적 허들 Zero ‘나만의 스토리’ 마인드맵 완성",
             size=12.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_footer(s10, "학술 근거 | Poston & Hanson (2010, N=1,496) · McLean (2013) / McAdams & McLean (2013) · Goodyear et al. (2005)")
    set_notes(s10, "우리 웹앱과 마인드맵은 세 가지 탄탄한 학술 근거 위에 설계되었습니다. Poston과 Hanson의 메타분석으로 개인화 통합 피드백의 동맹 효과(d=1.117)를 입증했고, McLean의 내러티브 정체성과 Goodyear의 개별기술적 개념도를 적용해 백지 자소서 허들을 없앤 자동 시냅스 매핑을 구현했습니다.")

    # =========================================================================
    # SLIDE 11: 3 Key Differentiators & Value (Maintained)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    set_bg(s11, WHITE)
    add_header(s11, "10 · 서비스의 3가지 차별적 가치", "‘노력 0%’ 연말결산 경험부터, AI 없는 진짜 내 스토리·맞춤 상담 연결까지", 12)

    vals = [
        ("① ‘노력 0%’ 스포티파이 연말결산 경험",
         "별도 수기 입력 없이 선물처럼 도착하는 별자리",
         "PLATO에 제출한 과제물과 교내 심리검사만으로 학기 말 나만의 마인드맵 별자리(Goodyear et al., 2005; McAdams & McLean, 2013)가 자동 도착합니다. 매 학기 준(Semi) 아카이빙으로 4년치가 자연스럽게 쌓입니다.",
         BLUE_SOFT, BLUE_BORDER, BLUE_DARK),
        ("② AI에는 없는 ‘진짜 내 스토리’ & 취업 근거",
         "4학년 취업·대학원 준비 시 대체 불가 데이터",
         "내가 수업에서 고른 주제와 과제 해결 방식이 종합 심리검사와 어떻게 맞물렸는지 교차 인사이트 카드로 축적됩니다. 4학년 때 남들과 절대 겹치지 않는 나만의 4년치 데이터 근거를 확보합니다.",
         TEAL_SOFT, TEAL, TEAL),
        ("③ 체크 한 번 ‘맞춤 해석 상담원 연결’",
         "교수님·선배·상담원과의 깊이 있는 연결",
         "매번 처음부터 설명할 필요 없이 내 학기 요약 시트를 체크 한 번으로 첨부해 첫 시간부터 깊이 있는 맞춤 해석 상담(교수님, 선배, 상담원)을 받을 수 있습니다.",
         RGBColor(0xEE, 0xF2, 0xFF), RGBColor(0x63, 0x66, 0xF1), RGBColor(0x43, 0x38, 0xCA)),
    ]
    for i, (t1, t2, desc, bgc, bdc, tc) in enumerate(vals):
        vy = 1.48 + i * 1.78
        add_rect(s11, 0.55, vy, 12.23, 1.58, fill_color=bgc, border_color=bdc, border_pt=1.3)
        add_text(s11, 0.85, vy + 0.16, 4.4, 0.38, t1, size=14.5, bold=True, color=tc)
        add_text(s11, 0.85, vy + 0.58, 4.4, 0.75, t2, size=12, bold=True, color=NAVY)
        add_rect(s11, 5.4, vy + 0.22, 0.02, 1.14, fill_color=bdc, rounded=False)
        add_text(s11, 5.65, vy + 0.22, 6.85, 1.18, desc, size=12, bold=False, color=TEXT)

    add_footer(s11, "기대 효과 | 자기이해 기반 삶의 선택 자유(Freedom) ↑ + 원클릭 맞춤 상담 연계 정서적 지지 ↑")
    set_notes(s11, "첫째, 노력 0%의 스포티파이 연말결산 경험. 둘째, AI가 쓸 수 없는 진짜 내 스토리. 셋째, 요약 시트 원클릭 첨부로 교수님·선배·상담원과 첫 시간부터 깊이 있는 상담이 가능합니다.")

    # =========================================================================
    # SLIDE 12: Closing (Maintained)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_bg(s12, NAVY)
    add_rect(s12, 0, 0, 13.333, 0.08, fill_color=BLUE, rounded=False)
    add_text(s12, 11.8, 0.28, 0.98, 0.3, "13 / 13", size=10.5, bold=True, color=RGBColor(0x94, 0xA3, 0xB8), align=PP_ALIGN.RIGHT)

    chain = [
        ("WHR 데이터", "고소득 한국 행복 병목은\n‘삶의 선택 자유’ 102위"),
        ("대학생 실태", "10명 중 7명 미래 불안\n진로·선택 자유 회복 필요"),
        ("웹 A/B 실증", "B안 CTR 81.8%(+21.8%p)\n모바일 100% 전환 검증"),
        ("나만의 스토리", "노력 0% 매 학기 아카이빙\n상담·취업까지 연결"),
    ]
    for i, (ct, cd) in enumerate(chain):
        cx = 0.65 + i * 3.08
        add_rect(s12, cx, 1.15, 2.82, 1.5, fill_color=RGBColor(0x1E, 0x29, 0x3B), border_color=BLUE)
        add_text(s12, cx + 0.15, 1.28, 2.52, 0.35, ct, size=13, bold=True, color=RGBColor(0x60, 0xA5, 0xFA), align=PP_ALIGN.CENTER)
        add_text(s12, cx + 0.15, 1.7, 2.52, 0.8, cd, size=11, bold=False, color=RGBColor(0xE2, 0xE8, 0xF0), align=PP_ALIGN.CENTER)

    add_text(s12, 0.85, 3.25, 11.6, 0.9,
             "“스펙은 결국 내 안의 시간 속에 있습니다.”",
             size=34, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s12, 0.85, 4.25, 11.6, 0.95,
             "4년치를 취업 직전 12개월에 억지로 회고하지 마세요.\n우리가 보낸 매 학기의 경험과 선택이 이미 가장 강력한 데이터이자 나만의 스토리입니다.",
             size=15.5, bold=False, color=RGBColor(0xCB, 0xD5, 0xE1), align=PP_ALIGN.CENTER)

    add_rect(s12, 3.16, 5.45, 7.0, 0.88, fill_color=BLUE)
    add_text(s12, 3.16, 5.45, 7.0, 0.88,
             "여러분, SHALL WE?  우리는 이번 년도도 정말 열심히 살았습니다.",
             size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_text(s12, 0.85, 6.65, 11.6, 0.4,
             "[데이터리터러시 교과목]  202306273 심리학과 김영은  |  감사합니다.",
             size=12, bold=False, color=RGBColor(0x94, 0xA3, 0xB8), align=PP_ALIGN.CENTER)

    set_notes(s12, "4년치를 취업 직전 12개월에 한 번에 기억해낼 수 없습니다. 스펙은 결국 내 안의 시간 속에 있습니다. 여러분, SHALL WE? 우리는 이번 년도도 정말 열심히 살았습니다. 감사합니다.")

    os.makedirs(os.path.dirname(OUT_PPT), exist_ok=True)
    prs.save(OUT_PPT)
    prs.save(ROOT_PPT)
    print("Saved PPT:", OUT_PPT)
    print("Saved Root PPT:", ROOT_PPT)


if __name__ == "__main__":
    build_deck()

"""Build the final 12-slide Lovable-styled PPTX matching all user revisions."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from lxml import etree

BASE_DIR = r"C:\Users\samsung\Desktop\final"
ASSETS_DIR = os.path.join(BASE_DIR, "outputs", "ppt_assets")
OUT_PPT = os.path.join(BASE_DIR, "부댕이의_자기이해_해방일지_Final.pptx")

FONT = "Malgun Gothic"
CREAM = RGBColor(0xF7, 0xF4, 0xED)
OFF_WHITE = RGBColor(0xFC, 0xFB, 0xF8)
WARM_TINT = RGBColor(0xF1, 0xED, 0xE3)
LIGHT_CREAM = RGBColor(0xEC, 0xEA, 0xE4)
CHARCOAL = RGBColor(0x1C, 0x1C, 0x1C)
CHARCOAL_SOFT = RGBColor(0x28, 0x27, 0x25)
MUTED = RGBColor(0x5F, 0x5F, 0x5D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE = RGBColor(0x1D, 0x5B, 0xBF)      # PNU Blue
BLUE_SOFT = RGBColor(0xEE, 0xF4, 0xFB)
BLUE_BORDER = RGBColor(0xC4, 0xD3, 0xE8)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_SOFT = RGBColor(0xF0, 0xFD, 0xFA)
ROSE = RGBColor(0xBE, 0x12, 0x3C)
ROSE_SOFT = RGBColor(0xFF, 0xF1, 0xF2)
AMBER = RGBColor(0xB4, 0x53, 0x09)
AMBER_SOFT = RGBColor(0xFF, 0xFB, 0xEB)
STAR_GOLD = RGBColor(0xF5, 0x9E, 0x0B)
STAR_SOFT = RGBColor(0xFD, 0xE6, 0x8A)


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_fade_transition(slide):
    """Add smooth PowerPoint fade transition (easing feel)."""
    p_ns = "http://schemas.openxmlformats.org/presentationml/2006/main"
    trans = etree.Element(f"{{{p_ns}}}transition", spd="med")
    etree.SubElement(trans, f"{{{p_ns}}}fade")
    slide._element.append(trans)


def add_rect(slide, x, y, w, h, fill_color=OFF_WHITE, border_color=LIGHT_CREAM, border_pt=1.0, rounded=True):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            sh.adjustments[0] = 0.05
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


def add_star(slide, x, y, size, color=STAR_GOLD, pts=4):
    st = MSO_SHAPE.STAR_4_POINT if pts == 4 else MSO_SHAPE.STAR_5_POINT
    sh = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(size), Inches(size))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    return sh


def add_sticker(slide, kind, x, y, size, color, rot=0):
    """Add playful star, triangle, or heart sticker."""
    shape_map = {
        "star": MSO_SHAPE.STAR_4_POINT,
        "star5": MSO_SHAPE.STAR_5_POINT,
        "triangle": MSO_SHAPE.ISOSCELES_TRIANGLE,
        "heart": MSO_SHAPE.HEART,
    }
    sh = slide.shapes.add_shape(shape_map[kind], Inches(x), Inches(y), Inches(size), Inches(size))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    if rot:
        sh.rotation = rot
    return sh


def add_rich_text(slide, x, y, w, h, segments, size=22, bold=True, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    """segments: list of (text, color, optional_bold, optional_size)"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = 1.2
    for seg in segments:
        txt = seg[0]
        col = seg[1]
        is_b = seg[2] if len(seg) > 2 else bold
        sz = seg[3] if len(seg) > 3 else size
        r = p.add_run()
        r.text = txt
        r.font.name = FONT
        r.font.size = Pt(sz)
        r.font.bold = is_b
        r.font.color.rgb = col
    return tb


def add_text(slide, x, y, w, h, text, size=14, bold=False, color=CHARCOAL, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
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
    p.line_spacing = 1.2
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=13, color=CHARCOAL, lead_color=CHARCOAL, space_after=6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.22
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


def add_header(slide, badge_text, title_text, num, total=12, dark=False, title_size=22):
    add_rect(slide, 0, 0, 13.333, 0.08, fill_color=BLUE if dark else CHARCOAL, border_color=None, rounded=False)
    pill_bg = CHARCOAL_SOFT if dark else WARM_TINT
    pill_bd = RGBColor(0x3F, 0x3E, 0x3B) if dark else LIGHT_CREAM
    pill_fg = OFF_WHITE if dark else CHARCOAL
    pill = add_rect(slide, 0.55, 0.25, 4.3, 0.34, fill_color=pill_bg, border_color=pill_bd)
    tf = pill.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = badge_text
    r.font.name = FONT
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = pill_fg

    add_text(slide, 0.55, 0.64, 12.23, 0.68, title_text, size=title_size, bold=True, color=OFF_WHITE if dark else CHARCOAL)
    add_text(slide, 11.8, 0.27, 0.98, 0.3, f"{num} / {total}", size=10.5, bold=True,
             color=RGBColor(0xB8, 0xB5, 0xAD) if dark else MUTED, align=PP_ALIGN.RIGHT)


def add_footer(slide, text, dark=False):
    lc = RGBColor(0x3A, 0x39, 0x36) if dark else LIGHT_CREAM
    add_rect(slide, 0.55, 7.03, 12.23, 0.015, fill_color=lc, border_color=None, rounded=False)
    fg = RGBColor(0xB8, 0xB5, 0xAD) if dark else MUTED
    add_text(slide, 0.55, 7.08, 12.23, 0.32, text, size=9, color=fg)


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Cover (No Slide 2! Enlarged Character + Stars + Full TOC)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, CHARCOAL)
    add_fade_transition(s1)
    add_rect(s1, 0, 0, 0.22, 7.5, fill_color=BLUE, border_color=None, rounded=False)

    # Decorative stars for aesthetic sparkle
    add_star(s1, 9.6, 0.45, 0.32, STAR_GOLD, pts=4)
    add_star(s1, 12.3, 0.9, 0.24, STAR_SOFT, pts=4)
    add_star(s1, 8.8, 1.35, 0.18, RGBColor(0x93, 0xC5, 0xFD), pts=4)
    add_star(s1, 12.5, 4.4, 0.22, STAR_GOLD, pts=4)

    add_rect(s1, 0.8, 0.55, 3.6, 0.36, fill_color=CHARCOAL_SOFT, border_color=RGBColor(0x3F, 0x3E, 0x3B))
    add_text(s1, 0.8, 0.55, 3.6, 0.36, "데이터리터러시 기말 프로젝트 · PNU Students", size=11.5, bold=True,
             color=RGBColor(0x93, 0xC5, 0xFD), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_text(s1, 0.8, 1.15, 8.6, 0.95, "부댕이의 자기이해 해방일지", size=46, bold=True, color=OFF_WHITE)
    add_text(s1, 0.8, 2.08, 8.6, 0.45, "자기이해 × 대학 생활 속 경험을 연결해, 나만의 선택 기준과 스토리를 찾다.",
             size=16.5, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))

    add_rect(s1, 0.8, 2.68, 8.45, 1.32, fill_color=CHARCOAL_SOFT, border_color=RGBColor(0x3F, 0x3E, 0x3B))
    add_rich_text(s1, 1.05, 2.74, 8.0, 1.2, [
        ("★ 해방(解放): 세상과 타인의 기준에서, 자기이해로 나만의 선택 기준을 찾다.\n", RGBColor(0xFD, 0xE0, 0x47), True, 16.5),
        ("“지금의 나에게, 앞으로의 나에게 줄 선물.  나만의 자기이해 보고서”", OFF_WHITE, False, 14.5),
    ], valign=MSO_ANCHOR.MIDDLE)

    # Full Table of Contents on Slide 1 (6 chapters)
    add_text(s1, 0.8, 4.15, 8.5, 0.35, "✦ 발표 전체 목차 (Contents)", size=13.5, bold=True, color=STAR_SOFT)
    toc = [
        ("01 데이터 출발점", "WHR 145국 & 선택 자유 102위"),
        ("02 선택 자유 예측", "단독 개선 시 67위→47위(+20)"),
        ("03 대학생 미래불안", "10명 중 7명 불안·진로 67.1%"),
        ("04 현장 병목 & 해법", "파편화 진단 → 자기이해 통합"),
        ("05 웹 A/B 테스트", "CTR 81.8%(+21.8%p) 실증"),
        ("06 리캡 웹앱 & 결론", "2026-2 실제 구현 & 해방일지"),
    ]
    for i, (t_head, t_sub) in enumerate(toc):
        col = i % 3
        row = i // 3
        tx = 0.8 + col * 2.85
        ty = 4.58 + row * 0.92
        add_rect(s1, tx, ty, 2.7, 0.8, fill_color=RGBColor(0x23, 0x26, 0x2E), border_color=RGBColor(0x3B, 0x82, 0xF6))
        add_text(s1, tx + 0.12, ty + 0.08, 2.46, 0.3, t_head, size=11.5, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
        add_text(s1, tx + 0.12, ty + 0.4, 2.46, 0.32, t_sub, size=10, color=OFF_WHITE)

    # Enlarged Budang character on right (cropped PNG -> large & crisp)
    s1.shapes.add_picture(os.path.join(ASSETS_DIR, "slide01_img1.png"), Inches(9.45), Inches(1.25), width=Inches(3.45))
    add_text(s1, 0.8, 6.68, 8.6, 0.4, "202306273  심리학과 김영은  |  World Happiness Report · 웹 A/B 테스트 · 2026-2 리캡 웹앱",
             size=12, color=RGBColor(0xB8, 0xB5, 0xAD))

    # =========================================================================
    # SLIDE 2: Problem 1 — WHR (Colored Title + New Lovable Chart)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_bg(s2, CREAM)
    add_fade_transition(s2)
    add_header(s2, "01 · 출발점 (WHR 데이터 분석)", "", 2)
    add_rich_text(s2, 0.55, 0.64, 12.23, 0.72, [
        ("경제·건강 ", CHARCOAL),
        ("최상위권(GDP 24위·건강 6위)", BLUE),
        (" 한국, ", CHARCOAL),
        ("낮은 행복(67위)의 병목은 ‘삶의 선택 자유’(102위)입니다.", ROSE),
    ], size=20.5, bold=True)

    add_rect(s2, 0.55, 1.42, 7.75, 4.35, fill_color=OFF_WHITE, border_color=LIGHT_CREAM)
    s2.shapes.add_picture(os.path.join(ASSETS_DIR, "slide03_img1.png"), Inches(0.68), Inches(1.52), width=Inches(7.5))

    add_rect(s2, 8.5, 1.42, 4.28, 2.1, fill_color=WARM_TINT, border_color=LIGHT_CREAM)
    add_text(s2, 8.7, 1.52, 3.9, 0.3, "WHR 데이터 요약 & 고소득은 행복과 무관", size=12, bold=True, color=CHARCOAL)
    add_text(s2, 8.7, 1.86, 3.9, 1.55,
             "• 데이터: WHR(2019~2025) 145국 7개년 패널(N=1,013)\n"
             "• 고소득 상위 25%(37국): GDP(p=0.0987), 건강수명 6위(p=0.6367) 모두 행복과 통계적 무관",
             size=11.2, color=CHARCOAL)

    add_rect(s2, 8.5, 3.65, 4.28, 2.12, fill_color=ROSE_SOFT, border_color=ROSE, border_pt=1.5)
    add_text(s2, 8.7, 3.74, 3.9, 0.3, "한국의 ‘삶의 선택 자유’ 순위", size=12, bold=True, color=ROSE)
    add_text(s2, 8.7, 4.06, 3.95, 0.42, "102위 / 145개국 (하위 30.1%)", size=17.5, bold=True, color=ROSE)
    add_text(s2, 8.7, 4.56, 3.9, 1.12,
             "• 개인의 자율감: 자신의 삶의 방식과 진로를 스스로 선택·통제하는 주관적 자유도\n"
             "• 고소득국 행복 상관 1위(r=0.6491) · 한국 종합 67위",
             size=10.8, color=CHARCOAL)

    add_rect(s2, 0.55, 5.92, 12.23, 0.95, fill_color=CHARCOAL, border_color=None)
    add_text(s2, 0.8, 5.92, 11.7, 0.95,
             "핵심 인사이트: “한국인은 왜 행복하지 않을까요?”  우리를 가로막는 병목은 ‘내가 원하는 삶을 주체적으로 선택하는 자유’의 결핍입니다.",
             size=15, bold=True, color=OFF_WHITE, valign=MSO_ANCHOR.MIDDLE)
    add_footer(s2, "출처: World Happiness Report (2019~2025, Kaggle) · 표본: 2025년 N=145개국 (고소득 상위 25% 37개국)")

    # =========================================================================
    # SLIDE 3: Prediction Model & What-If (Colored Title)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_bg(s3, CREAM)
    add_fade_transition(s3)
    add_header(s3, "02 · 거시 데이터 예측 모델 & 시뮬레이션", "", 3)
    add_rich_text(s3, 0.55, 0.64, 12.23, 0.7, [
        ("‘삶의 선택 자유’", ROSE),
        (" 개선 시, 한국 행복 순위는 67위 → 47위", CHARCOAL),
        ("(+20단계)", ROSE),
        (" 도약합니다.", CHARCOAL),
    ], size=22, bold=True)

    add_rect(s3, 0.55, 1.38, 12.23, 3.78, fill_color=OFF_WHITE, border_color=LIGHT_CREAM)
    s3.shapes.add_picture(os.path.join(ASSETS_DIR, "slide04_img1.png"), Inches(0.92), Inches(1.44), height=Inches(3.64))

    add_rect(s3, 0.55, 5.28, 6.2, 1.6, fill_color=OFF_WHITE, border_color=LIGHT_CREAM)
    add_text(s3, 0.78, 5.36, 5.8, 0.3, "예측 모델 검증 & 조건부 시뮬레이션", size=12.5, bold=True, color=CHARCOAL)
    add_text(s3, 0.78, 5.7, 5.8, 1.1,
             "• 설명력 검증: 6대 요인 랜덤포레스트 5-Fold CV R² = 0.885\n"
             "• 경제 대조군(GDP +10%): 6.133점(+0.093 → 61위, +6단계)\n"
             "• 선택 자유 상위 25%(1.015): 6.383점(+0.343 → 47위, +20단계)",
             size=11.5, color=CHARCOAL)

    add_rect(s3, 6.95, 5.28, 5.83, 1.6, fill_color=TEAL_SOFT, border_color=TEAL, border_pt=1.3)
    add_text(s3, 7.18, 5.36, 5.4, 0.3, "핵심 인사이트 & 미시 타겟 전환", size=12.5, bold=True, color=TEAL)
    add_text(s3, 7.18, 5.72, 5.4, 1.08,
             "GDP 10% 성장 시 순위 상승은 +6단계에 그치지만, ‘삶의 선택 자유’를 높일 시 GDP 성장 효과의 약 3.7배(+0.343점)가 상승하며 세계 47위로 도약합니다.",
             size=13, bold=True, color=CHARCOAL)
    add_footer(s3, "모델: 2025년 단면 OLS(N=145) & 2019~2025 패널 5-Fold CV(N=1,013)")

    # =========================================================================
    # SLIDE 4: Problem 2 — College Student Future Anxiety (Blue "진로 불안")
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_bg(s4, CREAM)
    add_fade_transition(s4)
    add_header(s4, "03 · 문제제기 2 (SO WHAT? 대학생 타겟: 미래불안)", "", 4)
    add_rich_text(s4, 0.55, 0.64, 12.23, 0.7, [
        ("‘선택 자율성’ 결핍은 대학생 현장에서 67.1%의 ", CHARCOAL),
        ("진로 불안", BLUE),
        ("으로 나타납니다.", CHARCOAL),
    ], size=22, bold=True)

    add_rect(s4, 0.55, 1.42, 7.65, 4.35, fill_color=OFF_WHITE, border_color=LIGHT_CREAM)
    s4.shapes.add_picture(os.path.join(ASSETS_DIR, "slide05_img1.png"), Inches(0.68), Inches(1.52), width=Inches(7.4))

    add_rect(s4, 8.4, 1.42, 4.38, 2.25, fill_color=CHARCOAL, border_color=None)
    add_text(s4, 8.62, 1.54, 3.95, 0.32, "거시 데이터 → 대학생 타겟 연결", size=12.5, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
    add_text(s4, 8.62, 1.92, 3.95, 1.65,
             "대학생 10명 중 약 7명이 미래 불안을 겪고 있으며, 불확실한 진로/일자리(67.1%)가 압도적 1위입니다.\n\n결국 나만의 기준(자기이해) 없이 외부 스펙에 쫓기며 ‘삶의 선택 자유’를 잃은 데서 비롯됩니다.",
             size=12, color=OFF_WHITE)

    add_rect(s4, 8.4, 3.82, 4.38, 1.95, fill_color=OFF_WHITE, border_color=LIGHT_CREAM)
    add_text(s4, 8.62, 3.92, 3.95, 0.3, "오픈서베이 2025 핵심 통계", size=12, bold=True, color=CHARCOAL)
    add_text(s4, 8.62, 4.28, 3.95, 1.4,
             "• 1·2위: 진로/일자리(67.1%), 미래 소득(54.7%)\n• 구조적 확장: 자산 형성(43.5%), 주거(34.4%), AI·기술 변화(25.8%), 노후·사회 변화(23.0%)",
             size=11.5, color=CHARCOAL)

    add_rect(s4, 0.55, 5.92, 12.23, 0.95, fill_color=WARM_TINT, border_color=LIGHT_CREAM)
    add_text(s4, 0.8, 5.92, 11.7, 0.95,
             "수치 해석: 불확실한 진로 및 일자리 불안(67.1%)이 가장 큰 것에 주목한다. 이는 ‘개인의 자율감’을 높이는 방향에서 대학생의 진로 불안과 연결해 해결해야 함을 시사한다.",
             size=13.5, bold=True, color=CHARCOAL, valign=MSO_ANCHOR.MIDDLE)
    add_footer(s4, "출처: 오픈서베이 『대학생 트렌드 리포트 2025』")

    # =========================================================================
    # SLIDE 5: Academic Literature (2 cards top -> Arrow -> Integrated Feedback below)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_bg(s5, CREAM)
    add_fade_transition(s5)
    add_header(s5, "04 · 해결을 위한 학술 근거", "개인의 자율감 및 대학생 미래불안, 해법은 ‘자기이해’와 ‘자기통합’입니다.", 5)

    top_cards5 = [
        ("왜 ‘자기이해’인가? — 선택기준 확립", "Campbell et al. (1996) · 최윤정·구본정(2010)",
         "외부 스펙이 아닌 ‘나에 대한 일관된 이해(자기개념 명확성)’가 있어야 만성적 자기 회의가 줄고 주체적 선택과 진로적응성이 높아집니다.",
         OFF_WHITE, LIGHT_CREAM),
        ("왜 ‘자기통합’인가? — 숙제 방식 실패", "McAdams & McLean (2013)",
         "심리검사지의 1회성 점수표나 직접 스펙을 적는 숙제 방식(기존 A안)으로는 흩어진 결과가 ‘내 이야기’로 통합되지 못합니다. 시간 속 실제 경험과 엮여야 합니다.",
         WARM_TINT, LIGHT_CREAM),
    ]
    for i, (t1, t2, desc, bgc, bdc) in enumerate(top_cards5):
        ax = 0.55 + i * 6.23
        add_rect(s5, ax, 1.38, 6.0, 2.15, fill_color=bgc, border_color=bdc, border_pt=1.3)
        add_text(s5, ax + 0.22, 1.48, 5.56, 0.4, t1, size=16.5, bold=True, color=CHARCOAL)
        add_text(s5, ax + 0.22, 1.9, 5.56, 0.3, t2, size=11, bold=True, color=MUTED)
        add_text(s5, ax + 0.22, 2.26, 5.56, 1.15, desc, size=12.5, color=CHARCOAL)

    # Downward Arrow connecting top 2 cards -> Bottom Integrated Feedback
    arr = s5.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(6.35), Inches(3.62), Inches(0.63), Inches(0.45))
    arr.fill.solid()
    arr.fill.fore_color.rgb = TEAL
    arr.line.fill.background()

    # Bottom wide card: How should it change? — Integrated Feedback
    add_rect(s5, 0.55, 4.14, 12.23, 1.75, fill_color=TEAL_SOFT, border_color=TEAL, border_pt=1.6)
    add_text(s5, 0.8, 4.24, 11.7, 0.42, "어떻게 바뀌어야 하는가? — 통합 피드백", size=17, bold=True, color=TEAL)
    add_text(s5, 0.8, 4.68, 11.7, 0.3, "Poston & Hanson (2010) 메타분석 (17개 연구, N=1,496)", size=11.5, bold=True, color=MUTED)
    add_text(s5, 0.8, 5.02, 11.7, 0.78,
             "단순 점수 통보가 아닌 개인화·통합 피드백(제안 B안)으로 전달할 때 유의미한 치료적 효과(d = 0.423)와 매우 큰 상담 몰입·동맹 효과(d = 1.117, 실험군 66%가 대조군 상회)가 나타납니다.",
             size=13, color=CHARCOAL)

    add_rect(s5, 0.55, 6.02, 12.23, 0.85, fill_color=CHARCOAL, border_color=None)
    add_text(s5, 0.8, 6.02, 11.7, 0.85,
             "결론 시사점: 대학생 삶의 선택 자유와 미래불안 개입을 위해서, 무엇보다 ‘자기이해’와 ‘자기통합’적인 방안이 필요함을 시사한다.",
             size=15, bold=True, color=OFF_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_footer(s5, "학술 출처: Campbell et al.(1996) · 최윤정·구본정(2010) · 김도연·조용래(2024) · Poston & Hanson(2010) · McAdams & McLean(2013)")

    # =========================================================================
    # SLIDE 6: Current Methodology & Bottleneck (SWAPPED: Now BEFORE Slide 7!)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_bg(s6, CREAM)
    add_fade_transition(s6)
    add_header(s6, "05 · 현재의 방법론 & 현장 병목", "지금의 자기이해 방법론: 학생역량 시스템 / 효원상담원 / 대학생들의 준비", 6, title_size=20.5)

    curr = [
        ("① 효원상담원 심리검사지 현황", "종이 결과지 · 일반화된 해석 한계",
         "• 통계표들을 학생 스스로 분석하기 어렵고 일반화된 해석에 그칩니다.\n\n• 종이 형태이므로 아카이빙 문제가 있으며 개인화된 결과지를 받기 어렵습니다.",
         OFF_WHITE, LIGHT_CREAM, CHARCOAL),
        ("② 학생역량 & 학생지원 시스템", "수기 입력의 번거로움",
         "• 학생역량지원시스템 비교과 기록 사이트가 운영되고 있으나,\n\n• 활동 내역을 학생이 개별적으로 직접 기입해야 해 지속적 기록으로 이어지기 어렵습니다.",
         AMBER_SOFT, AMBER, AMBER),
        ("③ 대학생들의 진로·취업 준비 실태", "외부 정보 + 커뮤니티 경험담 의존",
         "• 채용·기업 앱/사이트 48.9%, 인터넷 커뮤니티 36.6%, 대학생 커뮤니티·채용광고 각 33.6%, 학교 사이트 29.0%.\n\n• 공식 정보와 경험담 탐색으로 불안에 대응합니다.",
         TEAL_SOFT, TEAL, TEAL),
    ]
    for i, (t1, t2, desc, bgc, bdc, tc) in enumerate(curr):
        cx = 0.55 + i * 4.18
        add_rect(s6, cx, 1.48, 3.92, 3.2, fill_color=OFF_WHITE, border_color=bdc, border_pt=1.3)
        add_rect(s6, cx, 1.48, 3.92, 0.8, fill_color=bgc, border_color=bdc)
        add_text(s6, cx + 0.18, 1.54, 3.56, 0.34, t1, size=13.5, bold=True, color=tc)
        add_text(s6, cx + 0.18, 1.9, 3.56, 0.3, t2, size=11, bold=True, color=MUTED)
        add_text(s6, cx + 0.18, 2.42, 3.56, 2.15, desc, size=12, color=CHARCOAL)

    add_rect(s6, 0.55, 4.86, 12.23, 1.98, fill_color=CHARCOAL, border_color=None)
    add_text(s6, 0.85, 4.98, 11.6, 0.36, "진단: 왜 기존 시스템은 자기이해와 행동 변화로 이어지지 않는가?", size=15, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
    add_bullets(s6, 0.85, 5.42, 11.6, 1.35, [
        ("• 전달 방식의 한계:", "표준화된 결과지 한 장으로는 나에게 대입하기 힘들며, 4년치를 취업 직전에 한 번에 회고해야 합니다. 문제는 검사의 유무가 아니라 스펙 숙제처럼 던져주는 전달 방식입니다."),
        ("• 해결 방향:", "내 경험(학교생활)을 바탕으로 가시적으로 연계해 주면 행동이 달라질까? → 새로운 콘셉트 제안 & 웹 A/B 테스트 검증!"),
    ], size=12.8, color=OFF_WHITE, lead_color=STAR_SOFT, space_after=8)
    add_footer(s6, "현황 출처: 부산대 효원상담원·학생역량지원시스템 운영 현황 · 대학생 진로·취업 채널 활용 통계 (48.9% / 36.6% / 33.6% / 29.0%)")

    # =========================================================================
    # SLIDE 7: Solution Concept Bridge (Bright Sky-Blue + Star/Triangle/Heart Stickers)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    SKY_BG = RGBColor(0xE8, 0xF4, 0xFD)
    SKY_BORDER = RGBColor(0x93, 0xC5, 0xFD)
    PINK_HEART = RGBColor(0xF4, 0x3F, 0x5E)
    MINT_TRI = RGBColor(0x10, 0xB9, 0x81)
    set_bg(s7, SKY_BG)
    add_fade_transition(s7)
    add_rect(s7, 0, 0, 0.22, 7.5, fill_color=BLUE, border_color=None, rounded=False)

    # Playful Star, Triangle, Heart stickers scattered around
    add_sticker(s7, "star", 8.85, 0.45, 0.36, STAR_GOLD, rot=12)
    add_sticker(s7, "heart", 12.35, 0.72, 0.34, PINK_HEART, rot=10)
    add_sticker(s7, "triangle", 0.5, 6.45, 0.30, MINT_TRI, rot=-15)
    add_sticker(s7, "star5", 9.05, 6.2, 0.32, STAR_GOLD, rot=-8)
    add_sticker(s7, "heart", 8.35, 1.7, 0.26, PINK_HEART, rot=-12)
    add_sticker(s7, "triangle", 12.45, 5.8, 0.28, BLUE, rot=20)
    add_sticker(s7, "star", 4.6, 0.55, 0.24, STAR_GOLD, rot=5)

    add_rect(s7, 0.8, 0.55, 3.4, 0.36, fill_color=WHITE, border_color=SKY_BORDER)
    add_text(s7, 0.8, 0.55, 3.4, 0.36, "06 · SOLUTION 핵심 콘셉트", size=11.5, bold=True,
             color=BLUE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s7, 11.8, 0.27, 0.98, 0.3, "7 / 12", size=10.5, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)

    add_text(s7, 0.8, 1.15, 8.6, 0.85, "부댕이의 자기이해 해방일지", size=42, bold=True, color=CHARCOAL)
    add_text(s7, 0.8, 2.02, 8.6, 0.6, "나만을 위한 ‘나’에 대한 보고서: ‘우리 대학 생활 속 경험’을 연결한 심리 검사 결과지", size=18.5, bold=True, color=BLUE)

    add_rect(s7, 0.8, 2.95, 8.4, 3.45, fill_color=WHITE, border_color=SKY_BORDER, border_pt=1.8)
    add_text(s7, 1.0, 3.18, 8.0, 0.45, "★ 전문적 심리 검사 결과지", size=20.5, bold=True, color=AMBER, align=PP_ALIGN.CENTER)
    add_text(s7, 1.0, 3.68, 8.0, 0.4, "[나의 검사 결과지: TCI, MBTI, 직업적성검사 … ETC]", size=15, color=CHARCOAL, align=PP_ALIGN.CENTER)
    add_text(s7, 1.0, 4.22, 8.0, 0.45, "×", size=26, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    add_text(s7, 1.0, 4.78, 8.0, 0.45, "♥ 대학 생활 경험 결합", size=20.5, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
    add_text(s7, 1.0, 5.28, 8.0, 0.45, "[나만의 학교 도서관 기록, 학교 과제물, 수강한 수업]", size=15, color=CHARCOAL, align=PP_ALIGN.CENTER)

    s7.shapes.add_picture(os.path.join(ASSETS_DIR, "slide07_img1.png"), Inches(9.45), Inches(1.25), width=Inches(3.45))
    add_footer(s7, "핵심 공식 | 전문 심리 척도와 실제 캠퍼스 생활 경험의 교차 결합")

    # =========================================================================
    # SLIDE 8: A/B Test Design & Screens
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    set_bg(s8, CREAM)
    add_fade_transition(s8)
    add_header(s8, "07 · A/B 테스트 설계 및 실제 웹 화면", "기존 정보성 검사 결과지(A) vs 개인 경험 교차 아카이빙(B) 무작위 배정", 8)

    add_rect(s8, 0.55, 1.42, 5.95, 5.42, fill_color=OFF_WHITE, border_color=LIGHT_CREAM)
    add_rect(s8, 0.75, 1.56, 5.55, 0.64, fill_color=WARM_TINT, border_color=LIGHT_CREAM)
    add_text(s8, 0.88, 1.56, 5.3, 0.64, "A안 — 일반 심리 검사 결과지 및 기존의 취업 정보성 결과지", size=12.5, bold=True, color=MUTED, valign=MSO_ANCHOR.MIDDLE)
    s8.shapes.add_picture(os.path.join(ASSETS_DIR, "slide09_img1.png"), Inches(1.42), Inches(2.3), height=Inches(4.42))

    add_rect(s8, 6.83, 1.42, 5.95, 5.42, fill_color=OFF_WHITE, border_color=BLUE, border_pt=1.8)
    add_rect(s8, 7.03, 1.56, 5.55, 0.64, fill_color=BLUE_SOFT, border_color=BLUE_BORDER)
    add_text(s8, 7.16, 1.56, 5.3, 0.64, "B안 — 개인 경험 기반 및 여러 심리검사 결과를 종합해 교차 아카이빙", size=12.5, bold=True, color=BLUE, valign=MSO_ANCHOR.MIDDLE)
    s8.shapes.add_picture(os.path.join(ASSETS_DIR, "slide09_img2.png"), Inches(7.7), Inches(2.3), height=Inches(4.42))
    add_footer(s8, "실험 설계 | GitHub Pages + Google Sheets 실시간 로그 · JS 50:50 무작위 배정(localStorage 고정)")

    # =========================================================================
    # SLIDE 9: A/B Test Results (N=21)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_bg(s9, CREAM)
    add_fade_transition(s9)
    add_header(s9, "08 · A/B 테스트 실증 결과", "B안은 클릭률 +21.8%p 상승(81.8%), 모바일 100% 전환, 체류 중앙값 1.8배 기록", 9)

    add_rect(s9, 0.55, 1.4, 12.23, 3.65, fill_color=OFF_WHITE, border_color=LIGHT_CREAM)
    s9.shapes.add_picture(os.path.join(ASSETS_DIR, "slide10_img1.png"), Inches(0.85), Inches(1.48), width=Inches(11.6))

    add_rect(s9, 0.55, 5.18, 6.5, 1.7, fill_color=OFF_WHITE, border_color=LIGHT_CREAM)
    add_text(s9, 0.78, 5.28, 6.1, 0.3, "수치 해석 (표시값 → 비교 → 드라이버 → 의사결정)", size=12.5, bold=True, color=BLUE)
    add_bullets(s9, 0.78, 5.62, 6.1, 1.2, [
        ("• CTR 격차:", "B안 81.8%(9/11건) vs A안 60.0%(6/10건) → +21.8%p 높은 행동 전환."),
        ("• 경험 안정성:", "B안 자율성 5.89점(최소 4점) vs A안 5.00점(최소 3점) → +0.89점 우위."),
        ("• 모바일 UX:", "B안 모바일 CTR 100%(6/6건) 및 체류 중앙값 B 24.69초 > A 13.56초."),
    ], size=11.5, space_after=3)

    add_rect(s9, 7.25, 5.18, 5.53, 1.7, fill_color=AMBER_SOFT, border_color=AMBER)
    add_text(s9, 7.48, 5.28, 5.1, 0.3, "비판적 검증 (이상치·확증편향 점검)", size=12.5, bold=True, color=AMBER)
    add_bullets(s9, 7.48, 5.62, 5.1, 1.2, [
        ("• 평균의 함정 제거:", "A안 평균 체류(115.93초)는 623초 단일 이상치 착시이며 데스크톱 평균은 1.94초."),
        ("• 표본 한계 명시:", "총 21건 파일럿 샘플이므로 추가 수집이 필요하나 B안 확장 타당성 확인."),
    ], size=11.2, space_after=4)
    add_footer(s9, "표본: 총 21세션(A=10, B=11; 클릭 A=6, B=9) · 필터: dwell_ms/score 공란은 미클릭 처리")

    # =========================================================================
    # SLIDE 10: 2026-2 Recap Web App Demo
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    set_bg(s10, CHARCOAL)
    add_fade_transition(s10)
    add_header(s10, "09 · 서비스 전환 & 실제 데이터 구현", "“학생들이 손 하나 까딱 안 해도 B안 같은 결과지를 매 학기 받아볼 수 있다면?”", 10, dark=True)

    # Left 4 real campus photos
    coords = [(0.55, 1.5), (3.95, 1.5), (0.55, 4.18), (3.95, 4.18)]
    for i, (px, py) in enumerate(coords, 1):
        s10.shapes.add_picture(os.path.join(ASSETS_DIR, f"slide11_img{i}.png"), Inches(px), Inches(py), width=Inches(3.25), height=Inches(2.5))

    add_rect(s10, 7.55, 1.5, 5.23, 5.18, fill_color=CHARCOAL_SOFT, border_color=BLUE, border_pt=1.6)
    add_text(s10, 7.85, 1.8, 4.6, 0.4, "실제 ‘김영은’ 데이터 기반 프로토타입", size=16.5, bold=True, color=OFF_WHITE)
    add_text(s10, 7.85, 2.25, 4.6, 0.5, "2026-2학기 PNU 리캡(Recap) 웹앱", size=20.5, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))

    add_rect(s10, 7.85, 3.0, 4.63, 1.5, fill_color=RGBColor(0x23, 0x26, 0x2E), border_color=RGBColor(0x93, 0xC5, 0xFD), border_pt=1.2)
    add_text(s10, 8.0, 3.18, 4.33, 1.15,
             "🔒 개인정보 보호 안내\n실제 수업·과제·성향 데이터 보호를 위해\n외부 링크는 제외하고 화면 시연으로 대체합니다.",
             size=13.5, bold=True, color=OFF_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_text(s10, 7.85, 4.85, 4.63, 1.4,
             "“지금 12월인데 학교만 열심히 다닌 것 같은데,\n실제로는 엄청 열심히 무언가 한 것 같음.\n우리가 발견하지 못했던 거 아닐까?”",
             size=13.5, bold=True, color=RGBColor(0xBF, 0xDB, 0xFE), align=PP_ALIGN.CENTER)
    add_footer(s10, "이론 근거: McAdams & McLean (2013) · Goodyear et al. (2005) | 개인정보 보호를 위해 비공개 로컬 시연", dark=True)

    # =========================================================================
    # SLIDE 11: MERGED (Old 12P Academic 3 + Old 13P 3 Differentiators)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    set_bg(s11, CREAM)
    add_fade_transition(s11)
    add_header(s11, "10 · 서비스 핵심 가치 × 학술적 근거 결합", "학술 이론이 증명한 3가지 가치: 노력 0% 매핑 · 진짜 내 스토리 · 원클릭 상담", 11)

    merged = [
        ("① ‘노력 0%’ 연말결산 별자리",
         "Goodyear et al. (2005) 개별기술적 개념도",
         "• 학술 원리: 차원 점수 나열이 아닌 요소 간 연결망을 공간적으로 배치할 때 고유한 인지 구조가 포착됩니다.\n"
         "• 서비스 구현: 고난도 서사 통합을 백지 자소서 숙제로 떠넘기지 않고, PLATO 과제와 심리 척도를 시냅스 선으로 자동 매핑해 학기 말 선물처럼 도착합니다.",
         BLUE_SOFT, BLUE_BORDER, BLUE),
        ("② AI 없는 ‘진짜 내 스토리’",
         "McLean (2013) 내러티브 정체성 이론",
         "• 학술 원리: 추상적 성격 점수(TCI 백분위)만 본다고 정체성이 확립되지 않으며, 구체적 에피소드와 내면 성향을 인과적으로 엮을 때 삶의 통일성을 얻습니다.\n"
         "• 서비스 구현: 내가 고른 수업 주제와 과제 해결 방식이 심리검사와 교차 축적되어 4년치 대체 불가 스토리 근거가 됩니다.",
         TEAL_SOFT, TEAL, TEAL),
        ("③ 체크 한 번 ‘맞춤 상담 연결’",
         "Poston & Hanson (2010) 통합 피드백 (N=1,496)",
         "• 학술 원리: 단순 점수 통보가 아닌 개인화·통합 피드백 시 치료적 효과(d=0.423)와 상담 몰입·동맹(d=1.117, 대조군 66% 상회)이 극대화됩니다.\n"
         "• 서비스 구현: 학기 요약 시트를 체크 한 번으로 첨부해 교수님·선배·상담원과 첫 시간부터 깊이 있는 맞춤 상담을 연결합니다.",
         AMBER_SOFT, AMBER, AMBER),
    ]
    for i, (t1, t2, body, bgc, bdc, tc) in enumerate(merged):
        tx = 0.55 + i * 4.18
        add_rect(s11, tx, 1.48, 3.92, 4.6, fill_color=OFF_WHITE, border_color=bdc, border_pt=1.5)
        add_rect(s11, tx, 1.48, 3.92, 0.92, fill_color=bgc, border_color=bdc)
        add_text(s11, tx + 0.16, 1.54, 3.6, 0.38, t1, size=14, bold=True, color=tc)
        add_text(s11, tx + 0.16, 1.96, 3.6, 0.34, t2, size=10.8, bold=True, color=CHARCOAL)
        add_text(s11, tx + 0.18, 2.56, 3.56, 3.35, body, size=11.8, color=CHARCOAL)

    add_rect(s11, 0.55, 6.22, 12.23, 0.68, fill_color=CHARCOAL, border_color=None)
    add_text(s11, 0.8, 6.22, 11.7, 0.68,
             "통합 결론: [자동 개념도 매핑] × [내러티브 정체성] × [개인화 통합 피드백(d=1.117)] = 자기이해 기반 선택 자유(Freedom) 실현",
             size=13, bold=True, color=OFF_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_footer(s11, "학술 근거: Goodyear et al.(2005) · McLean(2013) / McAdams & McLean(2013) · Poston & Hanson(2010, N=1,496)")

    # =========================================================================
    # SLIDE 12: Bright Recap-Style Closing — "우리답게 살아가보자, 부댕이들의 해방일지"
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_bg(s12, CREAM)
    add_fade_transition(s12)
    add_rect(s12, 0, 0, 13.333, 0.08, fill_color=BLUE, border_color=None, rounded=False)

    # Bright decorative stars
    add_star(s12, 0.75, 0.45, 0.34, STAR_GOLD, pts=4)
    add_star(s12, 12.1, 0.65, 0.28, BLUE, pts=4)
    add_star(s12, 1.4, 5.9, 0.22, TEAL, pts=4)
    add_star(s12, 11.8, 5.7, 0.26, STAR_GOLD, pts=4)
    add_text(s12, 11.8, 0.27, 0.98, 0.3, "12 / 12", size=10.5, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)

    # Top 4 bright summary pills
    recap_pills = [
        ("WHR 출발점", "선택 자유 102위 발견"),
        ("대학생 현장", "진로 불안 67.1% 진단"),
        ("웹 A/B 실증", "B안 CTR 81.8%(+21.8%p)"),
        ("2026-2 리캡", "노력 0% 나만의 기록"),
    ]
    for i, (pt, pd) in enumerate(recap_pills):
        px = 0.75 + i * 2.32
        add_rect(s12, px, 0.85, 2.15, 0.92, fill_color=OFF_WHITE, border_color=BLUE_BORDER, border_pt=1.3)
        add_text(s12, px + 0.1, 0.95, 1.95, 0.32, pt, size=11.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
        add_text(s12, px + 0.1, 1.32, 1.95, 0.34, pd, size=10.5, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    # Bright main card like pnu_semester_recap_2026_2-v3.html
    add_rect(s12, 0.75, 2.05, 9.1, 4.45, fill_color=OFF_WHITE, border_color=BLUE_BORDER, border_pt=1.6)
    add_rect(s12, 1.15, 2.35, 3.3, 0.38, fill_color=BLUE_SOFT, border_color=BLUE_BORDER)
    add_text(s12, 1.15, 2.35, 3.3, 0.38, "★ PNU 자기이해 리캡의 약속", size=11.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_text(s12, 1.15, 2.95, 8.3, 1.1,
             "“우리답게 살아가보자,\n부댕이들의 자기이해 해방일지”",
             size=34, bold=True, color=CHARCOAL)
    add_text(s12, 1.15, 4.35, 8.3, 0.9,
             "남들의 스펙 기준에 나를 억지로 끼워 맞추기보다,\n내가 걸어온 시간과 선택을 연결해 나만의 기준으로 살아가는 힘.",
             size=16.5, bold=False, color=MUTED)

    add_rect(s12, 1.15, 5.45, 7.6, 0.74, fill_color=BLUE, border_color=None)
    add_text(s12, 1.15, 5.45, 7.6, 0.74,
             "여러분, SHALL WE?  오늘의 기록이 내일의 나를 자유롭게 합니다.",
             size=15.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Budang character on right in bright ending
    s12.shapes.add_picture(os.path.join(ASSETS_DIR, "slide01_img1.png"), Inches(9.95), Inches(1.45), width=Inches(3.0))
    add_text(s12, 0.75, 6.75, 11.8, 0.38,
             "[데이터리터러시 교과목]  202306273 심리학과 김영은  |  감사합니다.",
             size=12, bold=True, color=MUTED, align=PP_ALIGN.CENTER)

    prs.save(OUT_PPT)
    print("Saved Final 12-slide PPTX:", OUT_PPT)


if __name__ == "__main__":
    build()

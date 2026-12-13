"""Apply Lovable DESIGN.md styling & thematic polish to the user's 14-slide PPTX,
and extract embedded images for the interactive HTML presentation."""
import os
import shutil
import re
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = r"C:\Users\samsung\Desktop\final"
SRC_PPT = os.path.join(BASE_DIR, "나만의_스토리_최종발표_PPT.pptx")
BACKUP_PPT = os.path.join(BASE_DIR, "outputs", "나만의_스토리_사용자수정본_백업.pptx")
OUT_PPT = os.path.join(BASE_DIR, "부댕이의_자기이해_해방일지_Lovable_v2.pptx")
ASSETS_DIR = os.path.join(BASE_DIR, "outputs", "ppt_assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

# Lovable DESIGN.md Palette
CREAM = RGBColor(0xF7, 0xF4, 0xED)       # #f7f4ed Page & surface cream
OFF_WHITE = RGBColor(0xFC, 0xFB, 0xF8)   # #fcfbf8 Card / light text on dark
CHARCOAL = RGBColor(0x1C, 0x1C, 0x1C)    # #1c1c1c Primary text & dark surface
CHARCOAL_SOFT = RGBColor(0x28, 0x27, 0x25)
MUTED_GRAY = RGBColor(0x5F, 0x5F, 0x5D)  # #5f5f5d Secondary text
LIGHT_CREAM = RGBColor(0xEC, 0xEA, 0xE4) # #eceae4 Warm border / divider
WARM_TINT = RGBColor(0xF1, 0xED, 0xE3)   # Subtle warm card header fill
RING_BLUE = RGBColor(0x25, 0x63, 0xEB)   # Accent blue
WARM_AMBER = RGBColor(0xB4, 0x53, 0x09)
SOFT_ROSE = RGBColor(0xBE, 0x12, 0x3C)
SOFT_TEAL = RGBColor(0x0F, 0x76, 0x6E)

TYPO_FIXES = {
    "누적 패털": "누적 패널",
    "진로적응성성": "진로적응성",
    "방안이 필요함을시사한다.": "방안이 필요함을 시사한다.",
    "방안이 필요함을시사한다": "방안이 필요함을 시사한다",
    "출발점WHR데이터 분석ㅣ": "02 · 출발점 (WHR 데이터 분석)",
    "어떻게 접근 해야하는가?": "어떻게 접근해야 하는가?",
}

DARK_FILL_HEXES = {"0F172A", "1E293B", "172554", "1E3A8A", "143258"}
LIGHT_FILL_HEXES = {"FFFFFF", "F8FAFC", "EFF6FF", "F1F5F9", "F0FDFA", "FFFBEB", "EEF2FF", "FEF2F2"}


def get_rgb_hex(color_format):
    try:
        if color_format and color_format.type == 1 and color_format.rgb is not None:
            return str(color_format.rgb).upper()
    except Exception:
        pass
    return None


def style_pptx():
    # 1. Backup user's original edited PPTX
    shutil.copy2(SRC_PPT, BACKUP_PPT)
    print("Backed up user PPTX to:", BACKUP_PPT)

    prs = Presentation(SRC_PPT)
    total_slides = len(prs.slides)

    for idx, slide in enumerate(prs.slides, 1):
        # Set warm cream background on every slide (Lovable signature)
        bg_hex = None
        try:
            if slide.background.fill.type == 1:
                bg_hex = str(slide.background.fill.fore_color.rgb).upper()
        except Exception:
            pass

        is_dark_slide = bg_hex in DARK_FILL_HEXES

        slide.background.fill.solid()
        # Keep Slide 1, 11, 14 either warm cream or deep charcoal?
        # DESIGN.md: "Don't use pure white (#ffffff) as a page background — the cream is intentional"
        # Let's make Slide 1 & 14 Deep Charcoal (#1C1C1C) for editorial bookend contrast,
        # and Slides 2~13 Warm Cream (#F7F4ED)!
        if idx in (1, 7, 11, 14):
            slide.background.fill.fore_color.rgb = CHARCOAL
            is_dark_slide = True
        else:
            slide.background.fill.fore_color.rgb = CREAM
            is_dark_slide = False

        pic_count = 0
        for sh in slide.shapes:
            # Extract pictures for HTML deck
            if sh.shape_type == 13:  # PICTURE
                pic_count += 1
                img = sh.image
                ext = img.ext or "png"
                img_name = f"slide{idx:02d}_img{pic_count}.{ext}"
                with open(os.path.join(ASSETS_DIR, img_name), "wb") as wf:
                    wf.write(img.blob)
                continue

            # Flatten heavy drop shadows (Lovable: shallow depth, border-driven)
            try:
                sh.shadow.inherit = False
            except Exception:
                pass

            # Style shape fills & borders
            if sh.shape_type in (MSO_SHAPE.ROUNDED_RECTANGLE, MSO_SHAPE.RECTANGLE, 1, 5):
                try:
                    if sh.fill.type == 1:
                        fhex = get_rgb_hex(sh.fill.fore_color)
                        if fhex in DARK_FILL_HEXES:
                            sh.fill.fore_color.rgb = CHARCOAL_SOFT if is_dark_slide else CHARCOAL
                            if sh.line.fill.type == 1:
                                sh.line.color.rgb = RGBColor(0x3A, 0x39, 0x36)
                        elif fhex == "2563EB":
                            # Top thin bar or primary CTA button
                            if sh.height < Inches(0.15):
                                sh.fill.fore_color.rgb = CHARCOAL
                            else:
                                sh.fill.fore_color.rgb = CHARCOAL if not is_dark_slide else RING_BLUE
                        elif fhex in LIGHT_FILL_HEXES:
                            sh.fill.fore_color.rgb = OFF_WHITE if fhex == "FFFFFF" else WARM_TINT
                            if sh.line.fill.type == 1:
                                sh.line.color.rgb = LIGHT_CREAM
                                sh.line.width = Pt(1.0)
                except Exception:
                    pass

            # Style text & fix slide numbers + typos
            if sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        # Fix typos
                        for bad, good in TYPO_FIXES.items():
                            if bad in r.text:
                                r.text = r.text.replace(bad, good)
                        # Fix slide number denominator (e.g., "3 / 13" -> "3 / 14")
                        m = re.match(r"^\s*(\d+)\s*/\s*13\s*$", r.text)
                        if m:
                            r.text = f"{idx} / {total_slides}"

                        # Harmonize text colors to Lovable Charcoal / Off-White / Muted Gray
                        chex = get_rgb_hex(r.font.color)
                        if is_dark_slide:
                            if chex in ("0F172A", "1E293B"):
                                r.font.color.rgb = OFF_WHITE
                            elif chex in ("94A3B8", "CBD5E1"):
                                r.font.color.rgb = RGBColor(0xB8, 0xB5, 0xAD)
                            elif chex in ("60A5FA", "93C5FD", "BFDBFE"):
                                r.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)
                        else:
                            # On Cream / Off-white background (unless inside a dark charcoal card)
                            fhex = None
                            try:
                                if sh.fill.type == 1:
                                    fhex = get_rgb_hex(sh.fill.fore_color)
                            except Exception:
                                pass
                            in_dark_box = fhex in ("1C1C1C", "282725")
                            if in_dark_box:
                                if chex in ("0F172A", "1E293B"):
                                    r.font.color.rgb = OFF_WHITE
                            else:
                                if chex in ("0F172A", "1E293B"):
                                    r.font.color.rgb = CHARCOAL
                                elif chex == "64748B":
                                    r.font.color.rgb = MUTED_GRAY
                                elif chex == "1D4ED8":
                                    r.font.color.rgb = CHARCOAL

                        # Enlarge key headlines & callout takeaways for stronger readability
                        if not is_dark_slide and r.font.size is not None:
                            pt_val = r.font.size.pt
                            # Slide takeaway headline (~20pt) -> boost to 22.5pt
                            if 19.0 <= pt_val <= 22.0 and r.font.bold:
                                r.font.size = Pt(22.5)
                            # Key callout / insight box text (~12-15pt bold) -> boost +1.5pt
                            elif 12.0 <= pt_val <= 15.5 and r.font.bold:
                                r.font.size = Pt(pt_val + 1.5)

                        # Lovable uses Pretendard / Malgun Gothic cleanly
                        r.font.name = "Malgun Gothic"

    prs.save(OUT_PPT)
    print("Saved Lovable-styled PPTX:", OUT_PPT)
    print("Extracted assets:", sorted(os.listdir(ASSETS_DIR)))


if __name__ == "__main__":
    style_pptx()

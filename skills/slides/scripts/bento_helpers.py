"""Reusable Bento and Editorial layout helpers for python-pptx (>= 1.0.2).

Provides 6 curated editorial themes with tinted neutrals, 0.125 in grid snapping,
borderless Bento surfaces, selective two-level Action Headers, Bento Process Steps,
KPI Hero Cards, Takeaway Strips, Pull Quotes, Booktabs native tables, and open-canvas
text blocks compatible with ``verify_pptx.py`` AABB and ``--design-audit`` rules.
"""

from dataclasses import dataclass
import math

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Emu, Inches, Pt

# Standard 16:9 canvas dimensions (12191950 x 6858000 EMU)
SLIDE_WIDTH_16_9 = Inches(13.333)
SLIDE_HEIGHT_16_9 = Inches(7.5)
GRID_UNIT = Inches(0.125)

# Default 60-30-10 Bento / Editorial palette (preserved for backward compatibility)
CANVAS_LIGHT = RGBColor(255, 255, 255)       # #FFFFFF
CANVAS_WARM = RGBColor(248, 247, 238)        # #F8F7EE
CANVAS_DARK = RGBColor(15, 23, 42)           # #0F172A

BENTO_SURFACE_LIGHT = RGBColor(248, 250, 252)  # #F8FAFC (3-5% desaturated)
BENTO_SURFACE_ALT = RGBColor(241, 245, 249)    # #F1F5F9
BENTO_SURFACE_DARK = RGBColor(30, 41, 59)      # #1E293B

TEXT_PRIMARY = RGBColor(15, 23, 42)          # #0F172A
TEXT_SECONDARY = RGBColor(71, 85, 105)       # #475569
TEXT_MUTED = RGBColor(100, 116, 139)         # #64748B
TEXT_WHITE = RGBColor(255, 255, 255)         # #FFFFFF

ACCENT_BLUE = RGBColor(37, 99, 235)          # #2563EB
ACCENT_EMERALD = RGBColor(5, 150, 105)       # #059669
ACCENT_CORAL = RGBColor(225, 29, 72)         # #E11D48
ACCENT_AMBER = RGBColor(217, 119, 6)         # #D97706

# Editorial & Swiss font pairings
FONT_EDITORIAL_TITLE = "Georgia"
FONT_SWISS_TITLE = "Trebuchet MS"
FONT_BODY = "Segoe UI"


def rgb_to_hex(rgb: RGBColor) -> str:
    """Return 6-character uppercase hex string without '#'."""
    return f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


@dataclass(frozen=True)
class SlideTheme:
    """Curated design system theme with tinted neutrals and native font pairings."""

    name: str
    canvas: RGBColor
    surface: RGBColor
    surface_alt: RGBColor
    ink_primary: RGBColor
    ink_secondary: RGBColor
    ink_muted: RGBColor
    accent: RGBColor
    accent_soft: RGBColor
    border_subtle: RGBColor
    font_title: str
    font_body: str
    badge_text: RGBColor = TEXT_WHITE
    extra_allowed_hex: tuple[str, ...] = ()

    def allowed_hex_set(self) -> set[str]:
        """Return uppercase 6-char hex codes allowed by this theme."""
        base = {
            rgb_to_hex(self.canvas),
            rgb_to_hex(self.surface),
            rgb_to_hex(self.surface_alt),
            rgb_to_hex(self.ink_primary),
            rgb_to_hex(self.ink_secondary),
            rgb_to_hex(self.ink_muted),
            rgb_to_hex(self.accent),
            rgb_to_hex(self.accent_soft),
            rgb_to_hex(self.border_subtle),
            rgb_to_hex(self.badge_text),
            "FFFFFF",
            "000000",
        }
        base.update(code.lstrip("#").upper() for code in self.extra_allowed_hex)
        return base

    def allowed_fonts(self) -> set[str]:
        """Return font families authorized for this theme (plus editorial & code/math defaults)."""
        return {
            self.font_title,
            self.font_body,
            "Playfair Display",
            "Playfair Display Black",
            "Montserrat",
            "Montserrat SemiBold",
            "Quattrocento Sans",
            "PT Serif",
            "Georgia",
            "Consolas",
            "Courier New",
            "Cambria Math",
        }


THEMES: dict[str, SlideTheme] = {
    "editorial_ink": SlideTheme(
        name="editorial_ink",
        canvas=RGBColor(0xFA, 0xF8, 0xF5),
        surface=RGBColor(0xF2, 0xEF, 0xE9),
        surface_alt=RGBColor(0xE7, 0xE2, 0xD8),
        ink_primary=RGBColor(0x1C, 0x19, 0x17),
        ink_secondary=RGBColor(0x44, 0x40, 0x3C),
        ink_muted=RGBColor(0x57, 0x53, 0x4E),
        accent=RGBColor(0x9F, 0x12, 0x39),
        accent_soft=RGBColor(0xFC, 0xE7, 0xF3),
        border_subtle=RGBColor(0xD6, 0xD3, 0xD1),
        font_title="Georgia",
        font_body="Segoe UI",
        badge_text=TEXT_WHITE,
    ),
    "swiss_cobalt": SlideTheme(
        name="swiss_cobalt",
        canvas=RGBColor(0xFF, 0xFF, 0xFF),
        surface=RGBColor(0xF4, 0xF6, 0xFA),
        surface_alt=RGBColor(0xE8, 0xEE, 0xF7),
        ink_primary=RGBColor(0x0F, 0x17, 0x2A),
        ink_secondary=RGBColor(0x33, 0x41, 0x55),
        ink_muted=RGBColor(0x47, 0x55, 0x69),
        accent=RGBColor(0x1D, 0x4E, 0xD8),
        accent_soft=RGBColor(0xDB, 0xEA, 0xFE),
        border_subtle=RGBColor(0xCB, 0xD5, 0xE1),
        font_title="Trebuchet MS",
        font_body="Segoe UI",
        badge_text=TEXT_WHITE,
    ),
    "botanical_ivory": SlideTheme(
        name="botanical_ivory",
        canvas=RGBColor(0xF8, 0xFA, 0xF7),
        surface=RGBColor(0xEE, 0xF3, 0xEC),
        surface_alt=RGBColor(0xE1, 0xEA, 0xE0),
        ink_primary=RGBColor(0x14, 0x26, 0x1C),
        ink_secondary=RGBColor(0x2D, 0x4A, 0x3A),
        ink_muted=RGBColor(0x4A, 0x63, 0x55),
        accent=RGBColor(0x16, 0x65, 0x34),
        accent_soft=RGBColor(0xDC, 0xFC, 0xE7),
        border_subtle=RGBColor(0xC4, 0xD4, 0xC8),
        font_title="Georgia",
        font_body="Calibri",
        badge_text=TEXT_WHITE,
    ),
    "terracotta_stone": SlideTheme(
        name="terracotta_stone",
        canvas=RGBColor(0xFB, 0xF9, 0xF6),
        surface=RGBColor(0xF3, 0xED, 0xE4),
        surface_alt=RGBColor(0xE8, 0xDF, 0xD1),
        ink_primary=RGBColor(0x29, 0x25, 0x24),
        ink_secondary=RGBColor(0x44, 0x40, 0x3C),
        ink_muted=RGBColor(0x57, 0x53, 0x4E),
        accent=RGBColor(0xB4, 0x3B, 0x0E),
        accent_soft=RGBColor(0xFF, 0xED, 0xD5),
        border_subtle=RGBColor(0xD6, 0xCF, 0xC7),
        font_title="Palatino Linotype",
        font_body="Segoe UI",
        badge_text=TEXT_WHITE,
        extra_allowed_hex=("C2410C",),
    ),
    "academic_navy": SlideTheme(
        name="academic_navy",
        canvas=RGBColor(0xFC, 0xFD, 0xFE),
        surface=RGBColor(0xEF, 0xF3, 0xF8),
        surface_alt=RGBColor(0xE2, 0xE8, 0xF0),
        ink_primary=RGBColor(0x10, 0x2A, 0x43),
        ink_secondary=RGBColor(0x24, 0x3B, 0x53),
        ink_muted=RGBColor(0x48, 0x65, 0x81),
        accent=RGBColor(0x1E, 0x3A, 0x8A),
        accent_soft=RGBColor(0xDB, 0xEA, 0xFE),
        border_subtle=RGBColor(0xCB, 0xD5, 0xE1),
        font_title="Cambria",
        font_body="Calibri",
        badge_text=TEXT_WHITE,
        extra_allowed_hex=("B45309",),
    ),
    "midnight_amber": SlideTheme(
        name="midnight_amber",
        canvas=RGBColor(0x0B, 0x11, 0x20),
        surface=RGBColor(0x16, 0x20, 0x32),
        surface_alt=RGBColor(0x1E, 0x29, 0x3B),
        ink_primary=RGBColor(0xF8, 0xFA, 0xFC),
        ink_secondary=RGBColor(0xCB, 0xD5, 0xE1),
        ink_muted=RGBColor(0x94, 0xA3, 0xB8),
        accent=RGBColor(0xF5, 0x9E, 0x0B),
        accent_soft=RGBColor(0x27, 0x23, 0x1A),
        border_subtle=RGBColor(0x33, 0x41, 0x55),
        font_title="Trebuchet MS",
        font_body="Segoe UI",
        badge_text=RGBColor(0x0B, 0x11, 0x20),
    ),
}


def get_theme(name: str = "editorial_ink") -> SlideTheme:
    """Return a curated SlideTheme by key, raising ValueError if unknown."""
    if name not in THEMES:
        available = ", ".join(sorted(THEMES))
        raise ValueError(f"Tema desconocido '{name}'. Disponibles: {available}")
    return THEMES[name]


def _resolve_theme(theme: SlideTheme | None) -> SlideTheme:
    return theme if theme is not None else THEMES["editorial_ink"]


def snap(val) -> Emu:
    """Snap an inch value (float or int < 100) or EMU length to the 0.125 in grid."""
    if isinstance(val, float) or (isinstance(val, int) and abs(val) < 100):
        snapped_inches = round(float(val) / 0.125) * 0.125
        return Inches(snapped_inches)
    unit = int(GRID_UNIT)
    return Emu(int(round(int(val) / unit) * unit))


def apply_canvas_bg(slide, theme: SlideTheme | None = None):
    """Apply solid canvas background color from the active SlideTheme."""
    resolved = _resolve_theme(theme)
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = resolved.canvas
    return slide.background


def _disable_shape_effects(shape) -> None:
    """Strip inherited Office theme drop shadows (p:style/a:effectRef) for a flat surface."""
    for eff_ref in shape._element.xpath("./p:style/a:effectRef"):
        eff_ref.set("idx", "0")


def apply_soft_shadow(
    shape,
    blur_pt: float = 5.0,
    dist_pt: float = 2.5,
    alpha_pct: int = 14,
    angle_deg: float = 90.0,
    color_hex: str = "000000",
) -> None:
    """Apply a subtle, modern editorial drop shadow (OpenXML a:outerShdw) without heavy Office 2007 effects."""
    _disable_shape_effects(shape)
    sp_pr = shape._element.spPr
    existing = sp_pr.find(qn("a:effectLst"))
    if existing is not None:
        sp_pr.remove(existing)

    blur_rad = int(round(blur_pt * 12700))
    dist = int(round(dist_pt * 12700))
    direction = int(round(angle_deg * 60000))
    alpha_val = max(1000, min(100000, int(alpha_pct * 1000)))
    clean_hex = color_hex.lstrip("#").upper()

    effect_xml = (
        f'<a:effectLst {nsdecls("a")}>'
        f'<a:outerShdw blurRad="{blur_rad}" dist="{dist}" dir="{direction}" algn="ctr" rotWithShape="0">'
        f'<a:srgbClr val="{clean_hex}"><a:alpha val="{alpha_val}"/></a:srgbClr>'
        f"</a:outerShdw>"
        f"</a:effectLst>"
    )
    sp_pr.append(parse_xml(effect_xml))


def add_bento_surface(
    slide,
    left,
    top,
    width,
    height,
    bg_rgb=None,
    corner_radius=0.05,
    name=None,
    theme=None,
    border_rgb=None,
    border_pt=0.75,
    shadow=True,
):
    """Add a rounded-rectangle Bento card (Layer 1 surface) with optional subtle shadow and hairline border."""
    effective_bg = bg_rgb
    if effective_bg is None:
        effective_bg = theme.surface if theme is not None else BENTO_SURFACE_LIGHT
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = effective_bg
    if border_rgb is not None:
        card.line.color.rgb = border_rgb
        card.line.width = Pt(border_pt)
    else:
        card.line.fill.background()
    if shadow:
        apply_soft_shadow(card)
    else:
        _disable_shape_effects(card)
    if corner_radius is not None and len(card.adjustments) > 0:
        card.adjustments[0] = corner_radius
    if name:
        card.name = name
    return card


def add_action_header(
    slide,
    kicker_text,
    action_title_text,
    left=Inches(0.8),
    top=Inches(0.5),
    width=Inches(11.733),
    height=Inches(1.15),
    font_title=None,
    font_body=None,
    title_size=Pt(28),
    kicker_size=Pt(11.5),
    kicker_color=None,
    title_color=None,
    claim_id=None,
    theme=None,
):
    """Add a slide header with optional uppercase kicker (10-12 pt) and Action Title (28-30 pt).

    Pass ``kicker_text=None`` on non-section-opening slides to prevent eyebrow fatigue.
    """
    eff_font_title = font_title or (theme.font_title if theme is not None else FONT_EDITORIAL_TITLE)
    eff_font_body = font_body or (theme.font_body if theme is not None else FONT_BODY)
    eff_kicker_color = kicker_color or (theme.ink_muted if theme is not None else TEXT_MUTED)
    eff_title_color = title_color or (theme.ink_primary if theme is not None else TEXT_PRIMARY)

    textbox = slide.shapes.add_textbox(left, top, width, height)
    if claim_id:
        textbox.name = f"claim:{claim_id}"
    tf = textbox.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_top = 0
    tf.margin_right = 0
    tf.margin_bottom = 0

    has_kicker = kicker_text is not None and bool(str(kicker_text).strip())
    if has_kicker:
        p0 = tf.paragraphs[0]
        p0.space_after = Pt(3)
        r0 = p0.add_run()
        r0.text = str(kicker_text).strip().upper()
        r0.font.name = eff_font_body
        r0.font.size = kicker_size
        r0.font.bold = True
        r0.font.color.rgb = eff_kicker_color
        p1 = tf.add_paragraph()
    else:
        p1 = tf.paragraphs[0]

    r1 = p1.add_run()
    r1.text = action_title_text
    r1.font.name = eff_font_title
    r1.font.size = title_size
    r1.font.bold = True
    r1.font.color.rgb = eff_title_color
    return textbox


def add_bento_step(
    slide,
    step_num,
    title,
    description,
    left,
    top,
    width,
    height,
    accent_rgb=None,
    bg_rgb=None,
    font_body=None,
    title_color=None,
    body_color=None,
    claim_id=None,
    theme=None,
    badge_text_color=None,
):
    """Add a borderless Bento process step card with circular numeric badge and text block.

    Returns ``(surface, badge, textbox)`` so callers can register Layer 1/3 IDs in
    AABB overlap policies if needed.
    """
    eff_accent = accent_rgb or (theme.accent if theme is not None else ACCENT_BLUE)
    eff_bg = bg_rgb or (theme.surface if theme is not None else BENTO_SURFACE_LIGHT)
    eff_font_body = font_body or (theme.font_body if theme is not None else FONT_BODY)
    eff_title_color = title_color or (theme.ink_primary if theme is not None else TEXT_PRIMARY)
    eff_body_color = body_color or (theme.ink_secondary if theme is not None else TEXT_SECONDARY)
    eff_badge_text = badge_text_color or (theme.badge_text if theme is not None else TEXT_WHITE)

    surface = add_bento_surface(slide, left, top, width, height, bg_rgb=eff_bg)

    badge = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        left + Inches(0.2),
        top + Inches(0.2),
        Inches(0.38),
        Inches(0.38),
    )
    badge.fill.solid()
    badge.fill.fore_color.rgb = eff_accent
    badge.line.fill.background()
    _disable_shape_effects(badge)
    badge_tf = badge.text_frame
    badge_tf.word_wrap = False
    badge_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    badge_tf.margin_left = 0
    badge_tf.margin_right = 0
    badge_tf.margin_top = 0
    badge_tf.margin_bottom = 0
    p_badge = badge_tf.paragraphs[0]
    p_badge.alignment = PP_ALIGN.CENTER
    r_badge = p_badge.add_run()
    r_badge.text = f"{step_num:02d}"
    r_badge.font.name = eff_font_body
    r_badge.font.size = Pt(11)
    r_badge.font.bold = True
    r_badge.font.color.rgb = eff_badge_text

    textbox = slide.shapes.add_textbox(
        left + Inches(0.2),
        top + Inches(0.65),
        width - Inches(0.4),
        height - Inches(0.75),
    )
    if claim_id:
        textbox.name = f"claim:{claim_id}"
    tf = textbox.text_frame
    tf.word_wrap = True
    tf.margin_top = Pt(6)
    tf.margin_bottom = Pt(6)
    tf.margin_left = Pt(8)
    tf.margin_right = Pt(8)

    p_title = tf.paragraphs[0]
    p_title.space_after = Pt(4)
    r_title = p_title.add_run()
    r_title.text = title
    r_title.font.name = eff_font_body
    r_title.font.size = Pt(13)
    r_title.font.bold = True
    r_title.font.color.rgb = eff_title_color

    p_desc = tf.add_paragraph()
    p_desc.line_spacing = 1.15
    r_desc = p_desc.add_run()
    r_desc.text = description
    r_desc.font.name = eff_font_body
    r_desc.font.size = Pt(11)
    r_desc.font.color.rgb = eff_body_color

    return surface, badge, textbox


def add_kpi_hero(
    slide,
    value,
    label,
    delta=None,
    left=Inches(0.8),
    top=Inches(1.75),
    width=Inches(3.75),
    height=Inches(2.25),
    theme=None,
    claim_id=None,
    surface=True,
    surface_name=None,
    value_size=Pt(38),
    vertical_anchor=MSO_ANCHOR.TOP,
):
    """Add a KPI Hero card (or open KPI block if surface=False) with value, optional delta, and label.

    Defaults to ``MSO_ANCHOR.TOP`` so numbers align optically across cards of different heights.
    Returns ``(card_or_None, textbox)``.
    """
    t = _resolve_theme(theme)
    card = None
    if surface:
        card = add_bento_surface(
            slide,
            left,
            top,
            width,
            height,
            bg_rgb=t.surface,
            name=surface_name,
            theme=t,
        )
        pad_x = Inches(0.20)
        pad_y = Inches(0.20)
    else:
        pad_x = Inches(0.0)
        pad_y = Inches(0.0)

    textbox = slide.shapes.add_textbox(
        left + pad_x,
        top + pad_y,
        width - 2 * pad_x,
        height - 2 * pad_y,
    )
    if claim_id:
        textbox.name = f"claim:{claim_id}"
    tf = textbox.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = vertical_anchor
    tf.margin_top = Pt(4)
    tf.margin_bottom = Pt(4)
    tf.margin_left = Pt(4)
    tf.margin_right = Pt(4)

    p_val = tf.paragraphs[0]
    p_val.space_after = Pt(4)
    r_val = p_val.add_run()
    r_val.text = str(value)
    r_val.font.name = t.font_title
    r_val.font.size = value_size
    r_val.font.bold = True
    r_val.font.color.rgb = t.accent

    if delta is not None and str(delta).strip():
        p_delta = tf.add_paragraph()
        p_delta.space_after = Pt(4)
        r_delta = p_delta.add_run()
        r_delta.text = str(delta)
        r_delta.font.name = t.font_body
        r_delta.font.size = Pt(12)
        r_delta.font.bold = True
        r_delta.font.color.rgb = t.ink_primary

    p_label = tf.add_paragraph()
    p_label.line_spacing = 1.15
    r_label = p_label.add_run()
    r_label.text = str(label)
    r_label.font.name = t.font_body
    r_label.font.size = Pt(11.5)
    r_label.font.color.rgb = t.ink_secondary

    return card, textbox


def add_takeaway_strip(
    slide,
    text,
    left=Inches(0.8),
    top=Inches(6.25),
    width=Inches(11.733),
    height=Inches(0.75),
    theme=None,
    claim_id=None,
    prefix="CONCLUSIÓN CLAVE: ",
    surface_name=None,
):
    """Add a soft accent-tinted horizontal takeaway strip with single-box inline emphasis.

    Returns ``(surface, textbox)``.
    """
    t = _resolve_theme(theme)
    surface = add_bento_surface(
        slide,
        left,
        top,
        width,
        height,
        bg_rgb=t.accent_soft,
        corner_radius=0.04,
        name=surface_name,
        theme=t,
    )
    textbox = slide.shapes.add_textbox(
        left + Inches(0.18),
        top + Inches(0.06),
        width - Inches(0.36),
        height - Inches(0.12),
    )
    if claim_id:
        textbox.name = f"claim:{claim_id}"
    tf = textbox.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_top = Pt(3)
    tf.margin_bottom = Pt(3)
    tf.margin_left = Pt(4)
    tf.margin_right = Pt(4)

    p = tf.paragraphs[0]
    p.line_spacing = 1.15
    if prefix:
        r_pre = p.add_run()
        r_pre.text = prefix
        r_pre.font.name = t.font_body
        r_pre.font.size = Pt(11.5)
        r_pre.font.bold = True
        r_pre.font.color.rgb = t.accent

    r_txt = p.add_run()
    r_txt.text = text
    r_txt.font.name = t.font_body
    r_txt.font.size = Pt(11.5)
    r_txt.font.color.rgb = t.ink_primary

    return surface, textbox


def add_pull_quote(
    slide,
    quote,
    attribution=None,
    left=Inches(0.8),
    top=Inches(2.0),
    width=Inches(11.733),
    height=Inches(1.625),
    theme=None,
    claim_id=None,
):
    """Add an editorial pull quote with a single 0.06 in accent bar (non-overlapping).

    Returns ``(bar, textbox)``.
    """
    t = _resolve_theme(theme)
    bar_width = Inches(0.06)
    gap = Inches(0.22)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, bar_width, height)
    bar.fill.solid()
    bar.fill.fore_color.rgb = t.accent
    bar.line.fill.background()
    _disable_shape_effects(bar)

    textbox = slide.shapes.add_textbox(
        left + bar_width + gap,
        top,
        width - bar_width - gap,
        height,
    )
    if claim_id:
        textbox.name = f"claim:{claim_id}"
    tf = textbox.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_top = Pt(4)
    tf.margin_bottom = Pt(4)
    tf.margin_left = Pt(4)
    tf.margin_right = Pt(4)

    p_quote = tf.paragraphs[0]
    p_quote.line_spacing = 1.2
    r_quote = p_quote.add_run()
    r_quote.text = str(quote)
    r_quote.font.name = t.font_title
    r_quote.font.size = Pt(16)
    r_quote.font.italic = True
    r_quote.font.color.rgb = t.ink_primary

    if attribution is not None and str(attribution).strip():
        p_attr = tf.add_paragraph()
        p_attr.space_before = Pt(6)
        r_attr = p_attr.add_run()
        r_attr.text = f"— {attribution}"
        r_attr.font.name = t.font_body
        r_attr.font.size = Pt(11)
        r_attr.font.bold = True
        r_attr.font.color.rgb = t.ink_muted

    return bar, textbox


def _apply_cell_booktabs_borders(cell, top_hex=None, top_w=19050, bottom_hex=None, bottom_w=12700):
    """Set OpenXML cell borders in valid schema order: no vertical borders, optional top/bottom."""
    tc_pr = cell._tc.get_or_add_tcPr()
    for tag in ("lnL", "lnR", "lnT", "lnB"):
        existing = tc_pr.find(qn(f"a:{tag}"))
        if existing is not None:
            tc_pr.remove(existing)

    def _make_ln(tag_name, color_hex, width_emu):
        if color_hex:
            xml = (
                f'<a:{tag_name} {nsdecls("a")} w="{int(width_emu)}" cap="flat" cmpd="sng" algn="ctr">'
                f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill>'
                f"</a:{tag_name}>"
            )
        else:
            xml = f'<a:{tag_name} {nsdecls("a")}><a:noFill/></a:{tag_name}>'
        return parse_xml(xml)

    # CT_TableCellProperties schema requires lnL, lnR, lnT, lnB before fill properties.
    nodes = [
        _make_ln("lnL", None, 0),
        _make_ln("lnR", None, 0),
        _make_ln("lnT", top_hex, top_w),
        _make_ln("lnB", bottom_hex, bottom_w),
    ]
    for idx, node in enumerate(nodes):
        tc_pr.insert(idx, node)


def add_booktabs_table(
    slide,
    headers,
    rows,
    left=Inches(0.8),
    top=Inches(1.75),
    width=Inches(11.733),
    height=Inches(4.0),
    col_widths=None,
    theme=None,
    claim_id=None,
):
    """Add a native OpenXML table styled in academic booktabs style (no vertical borders).

    Returns ``table_shape``.
    """
    t = _resolve_theme(theme)
    n_rows = 1 + len(rows)
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    if claim_id:
        table_shape.name = f"claim:{claim_id}"

    table = table_shape.table
    table.first_row = True
    table.horz_banding = False
    table.vert_banding = False

    if col_widths is not None and len(col_widths) == n_cols:
        total_given = sum(int(w) for w in col_widths)
        for idx, col_w in enumerate(col_widths):
            if total_given > 0 and total_given != int(width):
                table.columns[idx].width = int(round(int(col_w) * int(width) / total_given))
            else:
                table.columns[idx].width = int(col_w)

    rule_hex = rgb_to_hex(t.ink_primary)
    subtle_hex = rgb_to_hex(t.border_subtle)
    last_row_idx = n_rows - 1

    for r_idx in range(n_rows):
        is_header = r_idx == 0
        is_last = r_idx == last_row_idx
        row_values = headers if is_header else rows[r_idx - 1]
        row_fill = t.surface_alt if is_header else (t.canvas if r_idx % 2 == 1 else t.surface)

        for c_idx in range(n_cols):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = row_fill
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.1)
            cell.margin_right = Inches(0.1)
            cell.margin_top = Inches(0.06)
            cell.margin_bottom = Inches(0.06)

            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(row_values[c_idx]) if c_idx < len(row_values) else ""
            r.font.name = t.font_body
            r.font.size = Pt(11.5) if is_header else Pt(11)
            r.font.bold = is_header
            r.font.color.rgb = t.ink_primary if is_header else t.ink_secondary

            if is_header:
                _apply_cell_booktabs_borders(
                    cell,
                    top_hex=rule_hex,
                    top_w=19050,
                    bottom_hex=rule_hex,
                    bottom_w=12700,
                )
            elif is_last:
                _apply_cell_booktabs_borders(
                    cell,
                    top_hex=None,
                    top_w=0,
                    bottom_hex=rule_hex,
                    bottom_w=19050,
                )
            else:
                _apply_cell_booktabs_borders(
                    cell,
                    top_hex=None,
                    top_w=0,
                    bottom_hex=subtle_hex,
                    bottom_w=6350,
                )

    return table_shape


def add_open_text_block(
    slide,
    title,
    bullets_or_runs,
    left=Inches(0.8),
    top=Inches(1.75),
    width=Inches(5.5),
    height=Inches(4.0),
    theme=None,
    claim_id=None,
):
    """Add a clean typographic block directly on the open canvas without a Bento card.

    ``bullets_or_runs`` accepts strings, ``(lead, body)`` tuples, or dicts with
    ``{"lead": ..., "body": ..., "accent": bool}``.
    Returns ``textbox``.
    """
    t = _resolve_theme(theme)
    textbox = slide.shapes.add_textbox(left, top, width, height)
    if claim_id:
        textbox.name = f"claim:{claim_id}"

    tf = textbox.text_frame
    tf.word_wrap = True
    tf.margin_top = Pt(4)
    tf.margin_bottom = Pt(4)
    tf.margin_left = Pt(4)
    tf.margin_right = Pt(4)

    first_para_used = False
    if title is not None and str(title).strip():
        p_title = tf.paragraphs[0]
        p_title.space_after = Pt(8)
        r_title = p_title.add_run()
        r_title.text = str(title)
        r_title.font.name = t.font_title
        r_title.font.size = Pt(16)
        r_title.font.bold = True
        r_title.font.color.rgb = t.ink_primary
        first_para_used = True

    for item in bullets_or_runs:
        p = tf.add_paragraph() if first_para_used else tf.paragraphs[0]
        first_para_used = True
        p.space_after = Pt(6)
        p.line_spacing = 1.18

        if isinstance(item, dict):
            lead = str(item.get("lead", ""))
            body = str(item.get("body", ""))
            lead_color = t.accent if item.get("accent") else t.ink_primary
            if lead:
                r_lead = p.add_run()
                r_lead.text = f"• {lead}" if not lead.startswith(("•", "—", "-")) else lead
                r_lead.font.name = t.font_body
                r_lead.font.size = Pt(11.5)
                r_lead.font.bold = True
                r_lead.font.color.rgb = lead_color
            if body:
                r_body = p.add_run()
                r_body.text = f" {body}" if lead else body
                r_body.font.name = t.font_body
                r_body.font.size = Pt(11.5)
                r_body.font.color.rgb = t.ink_secondary
        elif isinstance(item, (tuple, list)) and len(item) >= 2:
            lead, body = str(item[0]), str(item[1])
            r_lead = p.add_run()
            r_lead.text = f"• {lead}" if not lead.startswith(("•", "—", "-")) else lead
            r_lead.font.name = t.font_body
            r_lead.font.size = Pt(11.5)
            r_lead.font.bold = True
            r_lead.font.color.rgb = t.ink_primary

            r_body = p.add_run()
            r_body.text = f" {body}"
            r_body.font.name = t.font_body
            r_body.font.size = Pt(11.5)
            r_body.font.color.rgb = t.ink_secondary
        else:
            text_val = str(item)
            r_item = p.add_run()
            r_item.text = text_val if text_val.startswith(("•", "—", "-")) else f"• {text_val}"
            r_item.font.name = t.font_body
            r_item.font.size = Pt(11.5)
            r_item.font.color.rgb = t.ink_secondary

    return textbox

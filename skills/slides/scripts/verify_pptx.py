"""Validate PPTX geometry, dual content, and deterministic design audit. Requires python-pptx >= 1.0.2."""

import argparse
from collections import Counter
from dataclasses import dataclass
import io
import json
import math
from pathlib import Path
import re
import sys
import unicodedata
import zipfile

from PIL import Image, UnidentifiedImageError
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.exc import PackageNotFoundError
from pptx.util import Inches

try:
    from bento_helpers import THEMES, SlideTheme
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from bento_helpers import THEMES, SlideTheme

IDENTITY = (1, 0, 0, 1, 0, 0)
EPSILON = 2
A_NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
NOTES_ID = re.compile(r'^\[notes-id:([^\]]+)\]\s*')


@dataclass
class Item:
    slide: int
    shape_id: int
    name: str
    bounds: tuple
    text: str
    shape: object
    hidden: bool


def multiply(first, second):
    a, b, c, d, e, f = first
    g, h, i, j, k, l = second
    return (a*g+c*h, b*g+d*h, a*i+c*j, b*i+d*j, a*k+c*l+e, b*k+d*l+f)


def rotation_transform(shape):
    angle = math.radians(shape.rotation)
    cosine, sine = math.cos(angle), math.sin(angle)
    transforms = shape._element.xpath('./p:spPr/a:xfrm | ./p:grpSpPr/a:xfrm | ./p:xfrm')
    transform = transforms[0] if transforms else None
    flip_x = -1 if transform is not None and transform.get('flipH') in {'1', 'true'} else 1
    flip_y = -1 if transform is not None and transform.get('flipV') in {'1', 'true'} else 1
    center_x = shape.left + shape.width / 2
    center_y = shape.top + shape.height / 2
    a, b, c, d = cosine*flip_x, sine*flip_x, -sine*flip_y, cosine*flip_y
    return (a, b, c, d, center_x-a*center_x-c*center_y, center_y-b*center_x-d*center_y)


def shape_items(shapes, slide_number, parent=IDENTITY, hidden_parent=False):
    for shape in shapes:
        hidden = hidden_parent or any(node.get('hidden') in {'1', 'true'} for node in shape._element.xpath('./p:nvSpPr/p:cNvPr | ./p:nvPicPr/p:cNvPr | ./p:nvGrpSpPr/p:cNvPr | ./p:nvGraphicFramePr/p:cNvPr | ./p:nvCxnSpPr/p:cNvPr'))
        transform = multiply(parent, rotation_transform(shape))
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            if not shape.shapes:
                yield Item(slide_number, shape.shape_id, shape.name, (0, 0, 0, 0), '', shape, True)
                continue
            xfrm = shape._element.grpSpPr.xfrm
            scale_x = shape.width / xfrm.chExt.cx if xfrm.chExt.cx else 1
            scale_y = shape.height / xfrm.chExt.cy if xfrm.chExt.cy else 1
            mapping = (scale_x, 0, 0, scale_y, shape.left-scale_x*xfrm.chOff.x, shape.top-scale_y*xfrm.chOff.y)
            yield from shape_items(shape.shapes, slide_number, multiply(transform, mapping), hidden)
            continue
        corners = [(shape.left, shape.top), (shape.left+shape.width, shape.top), (shape.left, shape.top+shape.height), (shape.left+shape.width, shape.top+shape.height)]
        a, b, c, d, e, f = transform
        points = [(a*x+c*y+e, b*x+d*y+f) for x, y in corners]
        bounds = (min(x for x, _ in points), min(y for _, y in points), max(x for x, _ in points), max(y for _, y in points))
        text = ' '.join(shape._element.xpath('.//a:t/text()'))
        yield Item(slide_number, shape.shape_id, shape.name, bounds, text, shape, hidden)


def normalized(text):
    return ' '.join(unicodedata.normalize('NFC', text).split())


def overlaps(first, second):
    a, b, c, d = first
    e, f, g, h = second
    return min(c, g)-max(a, e) > EPSILON and min(d, h)-max(b, f) > EPSILON


def contains(outer, inner):
    return outer[0] <= inner[0]+EPSILON and outer[1] <= inner[1]+EPSILON and outer[2]+EPSILON >= inner[2] and outer[3]+EPSILON >= inner[3]


def transparent_color(element):
    alpha = element.xpath('./a:solidFill/*/a:alpha')
    return bool(alpha) and all(int(node.get('val', '100000')) == 0 for node in alpha)


def invisible(item, slide):
    shape = item.shape
    if item.hidden:
        return True
    width = item.bounds[2]-item.bounds[0]
    height = item.bounds[3]-item.bounds[1]
    if width <= EPSILON and height <= EPSILON:
        return True
    if shape.shape_type != MSO_SHAPE_TYPE.LINE and (width <= EPSILON or height <= EPSILON):
        return True
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        try:
            with Image.open(io.BytesIO(shape.image.blob)) as picture:
                return picture.convert('RGBA').getchannel('A').getbbox() is None
        except (UnidentifiedImageError, OSError):
            return False
    if item.text.strip():
        text_nodes = shape._element.xpath('.//a:r[a:t]')
        explicit_background = shape._element.xpath('./p:spPr/a:solidFill/a:srgbClr/@val') or slide._element.xpath('./p:cSld/p:bg/p:bgPr/a:solidFill/a:srgbClr/@val')
        hidden_runs = []
        for run in text_nodes:
            properties = run.xpath('./a:rPr')
            transparent = bool(properties) and transparent_color(properties[0])
            color = run.xpath('./a:rPr/a:solidFill/a:srgbClr/@val')
            same_color = bool(color and explicit_background) and color[0].upper() == explicit_background[0].upper()
            hidden_runs.append(transparent or same_color)
        return bool(hidden_runs) and all(hidden_runs)
    if shape.has_table or shape.has_chart:
        return False
    properties = shape._element.xpath('./p:spPr')
    if not properties:
        return False
    properties = properties[0]
    line = properties.xpath('./a:ln')
    line_visible = bool(line) and not line[0].xpath('./a:noFill') and not transparent_color(line[0])
    fill_visible = bool(properties.xpath('./a:solidFill | ./a:gradFill | ./a:pattFill | ./a:blipFill')) and not transparent_color(properties)
    inherited_style = bool(shape._element.xpath('./p:style/a:fillRef[@idx != "0"]')) and not properties.xpath('./a:noFill')
    inherited_line = shape.shape_type == MSO_SHAPE_TYPE.LINE and bool(shape._element.xpath('./p:style/a:lnRef[@idx != "0"]'))
    return not (line_visible or fill_visible or inherited_style or inherited_line)


def policy_for(data, filename, items):
    if not isinstance(data, dict) or any(not isinstance(data.get(key, []), list) for key in ('shapes', 'pairs')):
        raise ValueError('La política debe contener listas shapes y pairs')
    if any(not isinstance(record, dict) for key in ('shapes', 'pairs') for record in data.get(key, [])):
        raise ValueError('Cada permiso debe ser un objeto JSON')
    known = {(item.slide, item.shape_id) for item in items}
    metadata = {}
    pairs = set()
    for record in data.get('shapes', []):
        if record.get('pptx', filename) != filename:
            continue
        key = (int(record['slide']), int(record['id']))
        if key not in known or key in metadata:
            raise ValueError(f'Metadato de forma desconocido o repetido: {key}')
        if record['role'] not in {'container', 'content'} or not isinstance(record['layer'], int) or not record['group']:
            raise ValueError(f'Metadatos de capa/grupo inválidos: {key}')
        metadata[key] = record
    for record in data.get('pairs', []):
        if record.get('pptx', filename) != filename:
            continue
        slide_number = int(record['slide'])
        first, second = map(int, record['ids'])
        if first == second or not record.get('reason') or (slide_number, first) not in known or (slide_number, second) not in known:
            raise ValueError('Par de solape inválido o sin justificación')
        pairs.add((slide_number, *sorted((first, second))))
    return metadata, pairs


def allowed_overlap(first, second, metadata, pairs):
    if (first.slide, *sorted((first.shape_id, second.shape_id))) in pairs:
        return True
    first_meta = metadata.get((first.slide, first.shape_id), {})
    second_meta = metadata.get((second.slide, second.shape_id), {})
    for outer, inner, outer_meta, inner_meta in [(first, second, first_meta, second_meta), (second, first, second_meta, first_meta)]:
        if outer_meta.get('role') == 'container' and inner_meta.get('role') == 'content' and outer_meta.get('group') == inner_meta.get('group') and outer_meta['layer'] < inner_meta['layer'] and contains(outer.bounds, inner.bounds):
            return True
    return False


# ---------------------------------------------------------------------------
# Deterministic Design Audit Helpers (Hallmark + Impeccable, 0 LLM tokens)
# ---------------------------------------------------------------------------

def _hex_to_rgb_tuple(hex_str):
    cleaned = hex_str.lstrip('#').upper()
    return tuple(int(cleaned[i:i+2], 16) for i in (0, 2, 4))


def _relative_luminance(hex_str):
    r, g, b = _hex_to_rgb_tuple(hex_str)
    def _lin(c):
        v = c / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def wcag_contrast_ratio(fg_hex, bg_hex):
    """Return WCAG 2.1 contrast ratio between two 6-char hex colors."""
    l1 = _relative_luminance(fg_hex)
    l2 = _relative_luminance(bg_hex)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def _bounds_area(bounds):
    return max(0.0, float(bounds[2] - bounds[0])) * max(0.0, float(bounds[3] - bounds[1]))


def _shape_solid_fill_hex(shape):
    vals = shape._element.xpath('./p:spPr/a:solidFill/a:srgbClr/@val')
    return vals[0].upper() if vals else None


def _slide_bg_hex(slide):
    vals = slide._element.xpath('./p:cSld/p:bg/p:bgPr/a:solidFill/a:srgbClr/@val')
    return vals[0].upper() if vals else 'FFFFFF'


def _effective_bg_for_item(item, slide, slide_items, slide_bg):
    own = _shape_solid_fill_hex(item.shape)
    if own:
        return own
    candidates = []
    for other in slide_items:
        if other.shape_id == item.shape_id or other.hidden:
            continue
        if other.shape.shape_type == MSO_SHAPE_TYPE.LINE:
            continue
        fill_hex = _shape_solid_fill_hex(other.shape)
        if fill_hex and contains(other.bounds, item.bounds):
            candidates.append((_bounds_area(other.bounds), fill_hex))
    if candidates:
        candidates.sort(key=lambda pair: pair[0])
        return candidates[0][1]
    return slide_bg


def _has_visible_line(shape):
    """Return True if a Bento container has a heavy border (> 1.25 pt) or unstyled inherited border.

    Explicit hairline borders (<= 1.25 pt / 15875 EMU) are allowed for light conceptual cards.
    """
    sp_pr = shape._element.xpath('./p:spPr')
    if not sp_pr:
        return False
    ln = sp_pr[0].xpath('./a:ln')
    if ln:
        if ln[0].xpath('./a:noFill') or transparent_color(ln[0]):
            return False
        width_emu = int(ln[0].get('w', '0') or '0')
        if ln[0].xpath('./a:solidFill | ./a:gradFill | ./a:pattFill'):
            # Allow clean hairline borders (<= 1.25 pt = 15875 EMU)
            return width_emu > 15875
        if width_emu > 15875 and bool(shape._element.xpath('./p:style/a:lnRef[@idx != "0"]')):
            return True
        return False
    return bool(shape._element.xpath('./p:style/a:lnRef[@idx != "0"]'))


def _is_filled_card(item, slide_area):
    shape = item.shape
    if item.hidden or shape.has_table or shape.has_chart:
        return False
    if shape.shape_type != MSO_SHAPE_TYPE.AUTO_SHAPE:
        return False
    prst = shape._element.xpath('.//a:prstGeom/@prst')
    if not prst or prst[0] not in {'rect', 'roundRect', 'snip1Rect', 'snip2SameRect', 'snipRoundRect'}:
        return False
    w = item.bounds[2] - item.bounds[0]
    h = item.bounds[3] - item.bounds[1]
    area = _bounds_area(item.bounds)
    if w < Inches(0.8) or h < Inches(0.6) or area >= 0.85 * slide_area:
        return False
    sp_pr = shape._element.xpath('./p:spPr')
    if not sp_pr:
        return False
    has_fill = bool(sp_pr[0].xpath('./a:solidFill | ./a:gradFill')) and not transparent_color(sp_pr[0])
    inherited_fill = bool(shape._element.xpath('./p:style/a:fillRef[@idx != "0"]')) and not sp_pr[0].xpath('./a:noFill')
    return has_fill or inherited_fill


def _is_purple_blue_gradient(grad_el):
    stops = [c.upper() for c in grad_el.xpath('.//a:srgbClr/@val') if len(c) == 6]
    if len(stops) < 2:
        return False
    has_purple = False
    has_indigo_or_blue = False
    for h in stops:
        r, g, b = _hex_to_rgb_tuple(h)
        if b >= 140 and r >= 90 and b > g * 1.2 and r > g * 1.05:
            has_purple = True
        if b >= 150 and b > g * 1.15 and b >= r:
            has_indigo_or_blue = True
    return has_purple and has_indigo_or_blue


def _quantize_box(bounds):
    in_emu = 914400.0
    l, t, r, b = bounds
    return (
        round((l / in_emu) * 2) / 2.0,
        round((t / in_emu) * 2) / 2.0,
        round(((r - l) / in_emu) * 2) / 2.0,
        round(((b - t) / in_emu) * 2) / 2.0,
    )


def _load_theme_config(theme_name, palette_json):
    allowed_hex = None
    allowed_fonts = None
    if theme_name:
        if theme_name not in THEMES:
            raise ValueError(f"Tema desconocido para --theme: {theme_name}")
        t = THEMES[theme_name]
        allowed_hex = t.allowed_hex_set()
        allowed_fonts = t.allowed_fonts()
    if palette_json:
        data = json.loads(palette_json.read_text(encoding='utf-8'))
        hex_list = data.get('allowed_hex', [])
        if allowed_hex is None:
            allowed_hex = {'FFFFFF', '000000'}
        allowed_hex.update(c.lstrip('#').upper() for c in hex_list)
        fonts_list = data.get('allowed_fonts', [])
        if fonts_list:
            if allowed_fonts is None:
                allowed_fonts = {'Consolas', 'Courier New', 'Cambria Math'}
            allowed_fonts.update(fonts_list)
    return allowed_hex, allowed_fonts


def _audit_text_runs(item, slide_number, bg_hex, is_table_cell, errors, metrics_state):
    """Audit WCAG contrast and minimum font size on a shape or table cell element."""
    elem = item.shape._element if not is_table_cell else item._tc
    shape_id = item.shape_id if not is_table_cell else item._parent_shape_id
    shape_name = item.name if not is_table_cell else item._parent_shape_name
    bounds = item.bounds
    top_emu = bounds[1]

    paragraphs = elem.xpath('.//a:p')
    for p_idx, p in enumerate(paragraphs):
        p_def_rpr = p.xpath('./a:pPr/a:defRPr')
        p_sz = p_def_rpr[0].get('sz') if p_def_rpr else None
        p_bold = p_def_rpr[0].get('b') in {'1', 'true'} if p_def_rpr else False
        p_color = p_def_rpr[0].xpath('./a:solidFill/a:srgbClr/@val') if p_def_rpr else []

        for run in p.xpath('./a:r[a:t]'):
            txt = ''.join(run.xpath('./a:t/text()'))
            if not txt.strip():
                continue
            rpr = run.xpath('./a:rPr')
            sz_str = rpr[0].get('sz') if rpr and rpr[0].get('sz') else p_sz
            font_pt = int(sz_str) / 100.0 if sz_str else 18.0
            is_bold = (rpr[0].get('b') in {'1', 'true'}) if (rpr and rpr[0].get('b') is not None) else p_bold
            color_vals = (rpr[0].xpath('./a:solidFill/a:srgbClr/@val') if rpr else []) or p_color
            fg_hex = color_vals[0].upper() if color_vals else '000000'

            # 1. Minimum font size check (Floor)
            in_kicker_band = (not is_table_cell) and top_emu < Inches(0.85) and p_idx == 0 and len(txt.strip()) <= 75
            in_footer_band = (not is_table_cell) and top_emu > Inches(6.65)
            is_allowed_small = (9.0 <= font_pt < 11.0) and (in_kicker_band or in_footer_band)
            if metrics_state['min_font_pt'] is None or font_pt < metrics_state['min_font_pt']:
                if not is_allowed_small:
                    metrics_state['min_font_pt'] = font_pt
            if font_pt < 9.0 or (font_pt < 11.0 and not is_allowed_small):
                errors.append(
                    f'[Floor] Diapositiva {slide_number}, forma {shape_id} ({shape_name}): '
                    f'tamaño de fuente {font_pt:.1f} pt < mínimo permitido (11 pt en contenido)'
                )

            # 2. WCAG 2.1 contrast ratio check (Floor)
            is_large_text = font_pt >= 18.0 or (font_pt >= 14.0 and is_bold)
            required_ratio = 3.0 if is_large_text else 4.5
            ratio = wcag_contrast_ratio(fg_hex, bg_hex)
            if metrics_state['min_contrast'] is None or ratio < metrics_state['min_contrast']:
                metrics_state['min_contrast'] = ratio
            if ratio < required_ratio:
                errors.append(
                    f'[Floor] Diapositiva {slide_number}, forma {shape_id} ({shape_name}): '
                    f'contraste WCAG {ratio:.2f}:1 ({fg_hex} sobre {bg_hex}, {font_pt:.1f} pt) '
                    f'< {required_ratio:.1f}:1'
                )


def run_design_audit(presentation, items, metadata, theme_name=None, palette_json=None):
    """Run deterministic Hallmark + Impeccable design checks (0 LLM tokens)."""
    floor_errors = []
    reflex_warnings = []
    finish_warnings = []

    allowed_hex, allowed_fonts = _load_theme_config(theme_name, palette_json)
    slide_w = float(presentation.slide_width)
    slide_h = float(presentation.slide_height)
    slide_area = slide_w * slide_h

    metrics_state = {'min_contrast': None, 'min_font_pt': None}
    deck_fonts = set()
    unexpected_hex = set()
    unexpected_fonts = set()
    kicker_slides = 0
    fingerprints = []
    whitespace_by_slide = {}

    for slide_number, slide in enumerate(presentation.slides, 1):
        slide_items = [it for it in items if it.slide == slide_number and not it.hidden]
        slide_bg = _slide_bg_hex(slide)
        if allowed_hex is not None and slide_bg not in allowed_hex:
            unexpected_hex.add(slide_bg)

        # Check slide background gradients
        for grad in slide._element.xpath('./p:cSld/p:bg//a:gradFill'):
            if _is_purple_blue_gradient(grad):
                reflex_warnings.append(
                    f'[Reflex] Diapositiva {slide_number}: degradado fondo IA púrpura-azul detectado'
                )

        cards_on_slide = [it for it in slide_items if _is_filled_card(it, slide_area)]
        narrow_bars_count = 0
        slide_has_kicker = False
        slide_fp_boxes = []

        for item in slide_items:
            shape = item.shape
            w = item.bounds[2] - item.bounds[0]
            h = item.bounds[3] - item.bounds[1]
            meta = metadata.get((slide_number, item.shape_id), {})

            # 3a. Ban CHEVRON / homePlate (Floor)
            prst_list = shape._element.xpath('.//a:prstGeom/@prst')
            if any(p in {'chevron', 'homePlate'} for p in prst_list):
                floor_errors.append(
                    f'[Floor] Diapositiva {slide_number}, forma {item.shape_id} ({item.name}): '
                    f'forma prohibida ({",".join(prst_list)})'
                )

            # 3b. Ban visible borders on Bento containers (Floor)
            is_named_card = item.name.lower().startswith(('bento', 'card'))
            is_container = meta.get('role') == 'container' or is_named_card
            if not is_container and item in cards_on_slide:
                # Also detect implicit Bento containers that wrap at least one content textbox
                for other in slide_items:
                    if other.shape_id != item.shape_id and other.text.strip() and contains(item.bounds, other.bounds):
                        is_container = True
                        break
            if is_container and _has_visible_line(shape):
                floor_errors.append(
                    f'[Floor] Diapositiva {slide_number}, forma {item.shape_id} ({item.name}): '
                    f'borde sólido visible en contenedor Bento'
                )

            # 4b. Count narrow vertical bars for Side-Stripe check
            if (
                shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE
                and prst_list
                and prst_list[0] in {'rect', 'roundRect'}
                and 0 < w <= Inches(0.12)
                and h >= Inches(0.8)
            ):
                narrow_bars_count += 1

            # 5a. AI purple-blue gradient check
            for grad in shape._element.xpath('.//a:gradFill'):
                if _is_purple_blue_gradient(grad):
                    reflex_warnings.append(
                        f'[Reflex] Diapositiva {slide_number}, forma {item.shape_id} ({item.name}): '
                        f'degradado IA púrpura-azul detectado'
                    )

            # 5b. Font family & palette token collection
            for tf_name in shape._element.xpath('.//a:latin/@typeface'):
                if tf_name and not tf_name.startswith('+'):
                    deck_fonts.add(tf_name)
                    if allowed_fonts is not None and tf_name not in allowed_fonts:
                        unexpected_fonts.add(tf_name)
            if allowed_hex is not None:
                for hex_val in shape._element.xpath('.//a:srgbClr/@val'):
                    up = hex_val.upper()
                    if up not in allowed_hex:
                        unexpected_hex.add(up)

            # 1 & 2. Text runs audit (shapes and tables)
            if shape.has_table:
                shape_fill = _shape_solid_fill_hex(shape) or slide_bg
                for row in shape.table.rows:
                    for cell in row.cells:
                        cell_fills = cell._tc.xpath('./a:tcPr/a:solidFill/a:srgbClr/@val')
                        cell_bg = cell_fills[0].upper() if cell_fills else shape_fill

                        class _CellProxy:
                            def __init__(self, tc, bounds_val, sid, sname):
                                self._tc = tc
                                self.bounds = bounds_val
                                self._parent_shape_id = sid
                                self._parent_shape_name = sname

                        _audit_text_runs(
                            _CellProxy(cell._tc, item.bounds, item.shape_id, item.name),
                            slide_number,
                            cell_bg,
                            True,
                            floor_errors,
                            metrics_state,
                        )
            elif item.text.strip():
                eff_bg = _effective_bg_for_item(item, slide, slide_items, slide_bg)
                _audit_text_runs(item, slide_number, eff_bg, False, floor_errors, metrics_state)

                # Kicker detection
                first_p = shape._element.xpath('.//a:p')
                if first_p and item.bounds[1] < Inches(1.15):
                    p0_text = ''.join(first_p[0].xpath('.//a:t/text()')).strip()
                    r0_sz = first_p[0].xpath('.//a:rPr/@sz')
                    p0_pt = int(r0_sz[0]) / 100.0 if r0_sz else 18.0
                    alpha_chars = [ch for ch in p0_text if ch.isalpha()]
                    if len(alpha_chars) >= 3 and len(p0_text) <= 75 and p0_text == p0_text.upper() and p0_pt <= 12.5:
                        slide_has_kicker = True

                # 6. Rule 6 Text Budget & anti-hyphenation check
                if shape.has_text_frame and shape.text_frame.word_wrap:
                    tf = shape.text_frame
                    ml = (tf.margin_left if tf.margin_left is not None else Inches(0.1)) / 12700.0
                    mr = (tf.margin_right if tf.margin_right is not None else Inches(0.1)) / 12700.0
                    mt = (tf.margin_top if tf.margin_top is not None else Inches(0.05)) / 12700.0
                    mb = (tf.margin_bottom if tf.margin_bottom is not None else Inches(0.05)) / 12700.0
                    usable_w_pt = max(1.0, (w / 12700.0) - ml - mr)
                    usable_h_pt = max(1.0, (h / 12700.0) - mt - mb)

                    req_h_pt = 0.0
                    total_chars = 0
                    hyphen_flagged = set()
                    for para in tf.paragraphs:
                        p_text = para.text.strip()
                        if not p_text:
                            continue
                        total_chars += len(p_text)
                        p_sizes = [
                            run.font.size.pt
                            for run in para.runs
                            if run.text.strip() and run.font.size is not None
                        ]
                        p_pt = max(p_sizes) if p_sizes else 12.0
                        cpl = max(1.0, usable_w_pt / (p_pt * 0.52))
                        est_lines = max(1, math.ceil(len(p_text) / cpl))
                        req_h_pt += est_lines * (p_pt * 1.25)

                        if len(p_text.split()) > 1:
                            p_words = [
                                re.sub(r'^[^\w]+|[^\w]+$', '', tok)
                                for tok in p_text.split()
                                if '/' not in tok and ':' not in tok and '_' not in tok
                            ]
                            p_words = [wd for wd in p_words if len(wd) >= 8 and wd.isalpha()]
                            if p_words:
                                longest = max(p_words, key=len)
                                if longest not in hyphen_flagged and usable_w_pt < len(longest) * p_pt * 0.65:
                                    hyphen_flagged.add(longest)
                                    reflex_warnings.append(
                                        f'[Reflex] Diapositiva {slide_number}, forma {item.shape_id} ({item.name}): '
                                        f'riesgo de partición silábica en "{longest}"'
                                    )

                    if total_chars > 35 and req_h_pt > usable_h_pt * 0.95:
                        reflex_warnings.append(
                            f'[Reflex] Diapositiva {slide_number}, forma {item.shape_id} ({item.name}): '
                            f'desbordamiento estimado Regla 6 ({req_h_pt:.1f} pt > {usable_h_pt * 0.95:.1f} pt útiles)'
                        )

            # Layout fingerprint collection (main content zone, non-nested items)
            if item.bounds[1] >= Inches(1.25) and item.bounds[3] <= Inches(6.95) and w >= Inches(1.0) and h >= Inches(0.5):
                is_nested_inside_card = any(
                    card.shape_id != item.shape_id and contains(card.bounds, item.bounds)
                    for card in cards_on_slide
                )
                if not is_nested_inside_card:
                    slide_fp_boxes.append(_quantize_box(item.bounds))

        # 4a. Card-in-Card detection
        for idx, outer in enumerate(cards_on_slide):
            for inner in cards_on_slide[idx + 1:]:
                pair_outer, pair_inner = (outer, inner) if _bounds_area(outer.bounds) >= _bounds_area(inner.bounds) else (inner, outer)
                if contains(pair_outer.bounds, pair_inner.bounds) and _bounds_area(pair_outer.bounds) > _bounds_area(pair_inner.bounds) * 1.05:
                    reflex_warnings.append(
                        f'[Reflex] Diapositiva {slide_number}: Card-in-Card detectado '
                        f'(contenedor {pair_inner.shape_id} dentro de {pair_outer.shape_id})'
                    )

        # 4b. Side-Stripe repetitive check
        if narrow_bars_count >= 3:
            reflex_warnings.append(
                f'[Reflex] Diapositiva {slide_number}: Side-Stripe repetitivo ({narrow_bars_count} barras estrechas)'
            )

        if slide_has_kicker:
            kicker_slides += 1
        fingerprints.append(tuple(sorted(slide_fp_boxes)))

        # 8. Whitespace ratio via 160x90 grid sampling
        cols, rows_grid = 160, 90
        occupied = 0
        occupying_bounds = [
            it.bounds
            for it in slide_items
            if _bounds_area(it.bounds) < 0.85 * slide_area and (it.bounds[2] - it.bounds[0]) > 0 and (it.bounds[3] - it.bounds[1]) > 0
        ]
        for gy in range(rows_grid):
            cy = (gy + 0.5) * slide_h / rows_grid
            for gx in range(cols):
                cx = (gx + 0.5) * slide_w / cols
                if any(b[0] <= cx <= b[2] and b[1] <= cy <= b[3] for b in occupying_bounds):
                    occupied += 1
        ws_ratio = 1.0 - (occupied / (cols * rows_grid))
        whitespace_by_slide[slide_number] = round(ws_ratio, 4)
        if ws_ratio < 0.25:
            finish_warnings.append(
                f'[Finish] Diapositiva {slide_number}: espacio negativo insuficiente ({ws_ratio:.1%} < 25%)'
            )

    # 5b. Deck-level font family count and theme drift
    if len(deck_fonts) > 3:
        reflex_warnings.append(
            f'[Reflex] Deck: exceso de familias tipográficas ({len(deck_fonts)} > 3: {", ".join(sorted(deck_fonts))})'
        )
    if unexpected_hex:
        reflex_warnings.append(
            f'[Reflex] Deck: colores fuera del tema activo ({", ".join(sorted(unexpected_hex))})'
        )
    if unexpected_fonts:
        reflex_warnings.append(
            f'[Reflex] Deck: tipografías fuera del tema activo ({", ".join(sorted(unexpected_fonts))})'
        )

    # 7a. Kicker fatigue (> 70% on >= 4 slides)
    total_slides = len(presentation.slides)
    kicker_ratio = (kicker_slides / total_slides) if total_slides else 0.0
    if total_slides >= 4 and kicker_ratio > 0.70:
        reflex_warnings.append(
            f'[Reflex] Deck: fatiga de Kicker/Eyebrow ({kicker_slides}/{total_slides} = {kicker_ratio:.0%} > 70%)'
        )

    # 7b. Consecutive layout monotony (>= 3 consecutive slides with identical fingerprint)
    run_len = 1
    for i in range(1, len(fingerprints)):
        if fingerprints[i] and fingerprints[i] == fingerprints[i - 1]:
            run_len += 1
            if run_len == 3:
                reflex_warnings.append(
                    f'[Reflex] Diapositivas {i - 1}-{i + 1}: monotonía de layout en >= 3 diapositivas consecutivas'
                )
        else:
            run_len = 1

    avg_ws = round(sum(whitespace_by_slide.values()) / len(whitespace_by_slide), 4) if whitespace_by_slide else 0.0
    metrics = {
        'slide_count': total_slides,
        'kicker_slides': kicker_slides,
        'kicker_ratio': round(kicker_ratio, 4),
        'min_contrast_ratio': round(metrics_state['min_contrast'], 2) if metrics_state['min_contrast'] is not None else None,
        'min_body_font_pt': round(metrics_state['min_font_pt'], 1) if metrics_state['min_font_pt'] is not None else None,
        'font_families': sorted(deck_fonts),
        'unexpected_hex': sorted(unexpected_hex),
        'unexpected_fonts': sorted(unexpected_fonts),
        'whitespace_by_slide': whitespace_by_slide,
        'avg_whitespace': avg_ws,
        'layout_fingerprints': [list(fp) for fp in fingerprints],
        'floor_error_count': len(floor_errors),
        'reflex_warning_count': len(reflex_warnings),
        'finish_warning_count': len(finish_warnings),
    }
    return floor_errors, reflex_warnings, finish_warnings, metrics


def notes_text(slide):
    if not slide.has_notes_slide:
        return ''
    frame = slide.notes_slide.notes_text_frame
    return frame.text if frame is not None else ''


def verify_expected_content(path, presentation, items, expected_slides):
    errors = []
    if len(presentation.slides) != len(expected_slides):
        errors.append(f'{path.name}: el número de diapositivas difiere del guion aprobado')
    for number, (slide, expected) in enumerate(zip(presentation.slides, expected_slides), 1):
        prefix = f'{path.name}, diapositiva {number}'
        note = notes_text(slide)
        match = NOTES_ID.match(note)
        if (
            not match
            or match.group(1) != expected['notes_id']
            or normalized(note[match.end():]) != normalized(expected['notes'])
        ):
            errors.append(f'{prefix}: las notas difieren del guion aprobado')

        claims = Counter()
        texts = Counter()
        for item in items:
            if item.slide != number:
                continue
            text = item.shape.text_frame.text if item.shape.has_text_frame else item.text
            text = normalized(text)
            if item.name.startswith('claim:'):
                claims[(item.name.removeprefix('claim:'), text)] += 1
            elif text:
                texts[text] += 1
        expected_claims = Counter((key, normalized(value)) for key, value in expected['claims'].items())
        if claims != expected_claims:
            errors.append(f'{prefix}: las afirmaciones difieren del guion aprobado')

        if texts != Counter(normalized(text) for text in expected['texts']):
            errors.append(f'{prefix}: los bloques de texto difieren del guion aprobado')
    return errors


def inspect_presentation(path, policy, max_words):
    presentation = Presentation(path)
    errors, warnings = [], []
    items = [item for number, slide in enumerate(presentation.slides, 1) for item in shape_items(slide.shapes, number)]
    metadata, pairs = policy_for(policy, path.name, items)
    notes = {}
    claims = {}
    fallback_claims = Counter()
    for number, slide in enumerate(presentation.slides, 1):
        slide_items = [item for item in items if item.slide == number]
        note = notes_text(slide)
        note_id = f'slide-{number}'
        match = NOTES_ID.match(note)
        if match:
            note_id, note = match.group(1), note[match.end():]
        note = normalized(note)
        if len(note) < 30:
            errors.append(f'Diapositiva {number}: faltan notas completas del orador')
        if note_id in notes and notes[note_id] != note:
            errors.append(f'Notas inconsistentes para {note_id}')
        notes[note_id] = note
        word_count = sum(len(item.text.split()) for item in slide_items)
        if word_count > max_words:
            warnings.append(f'Diapositiva {number}: {word_count} palabras, presupuesto heurístico {max_words}')
        for item in slide_items:
            prefix = f'Diapositiva {number}, forma {item.shape_id} ({item.name})'
            left, top, right, bottom = item.bounds
            if left < -EPSILON or top < -EPSILON or right > presentation.slide_width+EPSILON or bottom > presentation.slide_height+EPSILON:
                errors.append(f'{prefix}: desbordamiento fuera del lienzo')
            if invisible(item, slide):
                errors.append(f'{prefix}: objeto o texto invisible')
            if item.name.startswith('claim:'):
                claim_id = item.name.partition(':')[2]
                value = normalized(item.text)
                if not claim_id or not value or (claim_id in claims and claims[claim_id] != value):
                    errors.append(f'{prefix}: identificador de afirmación vacío o inconsistente')
                claims[claim_id] = value
            elif item.text.strip():
                fallback_claims[normalized(item.text)] += 1
        for index, first in enumerate(slide_items):
            for second in slide_items[index+1:]:
                if overlaps(first.bounds, second.bounds) and not allowed_overlap(first, second, metadata, pairs):
                    errors.append(f'Diapositiva {number}: colisión AABB no autorizada entre {first.shape_id} y {second.shape_id}')
    if not presentation.slides:
        errors.append('La presentación carece de diapositivas')
    return errors, warnings, notes, claims, fallback_claims, presentation, items, metadata


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pptx', type=Path, required=True)
    parser.add_argument('--allow-overlap', type=Path, help='Política JSON con shapes y pairs explícitos')
    parser.add_argument('--compare-with', type=Path)
    parser.add_argument('--expected-content', type=Path, help='JSON de bloques, afirmaciones y notas del Blueprint aprobado por diapositiva')
    parser.add_argument('--max-words', type=int, default=80)
    parser.add_argument('--design-audit', action='store_true', help='Ejecuta auditoría determinista de diseño (Hallmark + Impeccable)')
    parser.add_argument('--theme', type=str, default=None, help='Tema de bento_helpers.THEMES para validar paleta y fuentes')
    parser.add_argument('--palette-json', type=Path, default=None, help='JSON opcional con allowed_hex y allowed_fonts')
    parser.add_argument('--json-report', type=Path, default=None, help='Exporta reporte estructurado JSON')
    args = parser.parse_args(argv)
    if args.max_words < 1:
        parser.error('--max-words debe ser positivo')
    policy = json.loads(args.allow_overlap.read_text(encoding='utf-8')) if args.allow_overlap else {}
    first = inspect_presentation(args.pptx, policy, args.max_words)
    errors, warnings = list(first[0]), list(first[1])
    expected_slides = None
    if args.expected_content:
        expected_slides = json.loads(args.expected_content.read_text(encoding='utf-8'))['slides']
        note_ids = [slide['notes_id'] for slide in expected_slides]
        if len(set(note_ids)) != len(note_ids):
            raise ValueError('El guion aprobado contiene identificadores de notas repetidos')
        errors.extend(verify_expected_content(args.pptx, first[5], first[6], expected_slides))
    classic_errors_count = len(errors)
    classic_warnings = list(warnings)

    audit_payload = None
    if args.design_audit:
        floor_errs, reflex_warns, finish_warns, metrics = run_design_audit(
            first[5],
            first[6],
            first[7],
            theme_name=args.theme,
            palette_json=args.palette_json,
        )
        errors.extend(floor_errs)
        warnings.extend(reflex_warns)
        warnings.extend(finish_warns)
        metrics['classic_error_count'] = classic_errors_count
        metrics['total_error_count'] = len(errors)
        metrics['total_warning_count'] = len(warnings)
        audit_payload = {
            'pptx': str(args.pptx),
            'theme': args.theme,
            'errors': errors,
            'warnings': warnings,
            'floor_errors': floor_errs,
            'reflex_warnings': reflex_warns,
            'finish_warnings': finish_warns,
            'classic_warnings': classic_warnings,
            'metrics': metrics,
        }

    if args.compare_with:
        second = inspect_presentation(args.compare_with, policy, args.max_words)
        errors.extend(second[0])
        warnings.extend(second[1])
        if expected_slides is not None:
            errors.extend(verify_expected_content(args.compare_with, second[5], second[6], expected_slides))
        else:
            if first[2] != second[2]:
                errors.append('Modo dual: discrepancia en las notas del orador')
            if first[3] != second[3] or first[4] != second[4]:
                errors.append('Modo dual: discrepancia en afirmaciones o texto académico')
        if args.design_audit:
            f2, r2, fn2, _ = run_design_audit(
                second[5],
                second[6],
                second[7],
                theme_name=args.theme,
                palette_json=args.palette_json,
            )
            errors.extend(f2)
            warnings.extend(r2)
            warnings.extend(fn2)

    if args.json_report:
        report_data = audit_payload or {
            'pptx': str(args.pptx),
            'theme': args.theme,
            'errors': errors,
            'warnings': warnings,
            'metrics': {
                'classic_error_count': classic_errors_count,
                'total_error_count': len(errors),
                'total_warning_count': len(warnings),
            },
        }
        args.json_report.parent.mkdir(parents=True, exist_ok=True)
        args.json_report.write_text(json.dumps(report_data, ensure_ascii=False, indent=2), encoding='utf-8')

    for message in warnings:
        print(f'AVISO: {message}')
    for message in errors:
        print(f'ERROR: {message}', file=sys.stderr)
    print(f'RESULTADO: {len(errors)} errores bloqueantes, {len(warnings)} avisos')
    return int(bool(errors))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, PackageNotFoundError) as error:
        print(f'ERROR: {error}', file=sys.stderr)
        sys.exit(2)

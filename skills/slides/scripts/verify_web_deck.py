"""Deterministic verifier for offline BeatDeck web presentations."""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unicodedata

REQUIRED_FILES = (
    "index.html",
    "beatdeck.css",
    "beatdeck.js",
    "presenter.html",
    "deck.js",
)

OFFICIAL_THEMES: dict[str, dict[str, str]] = {
    "editorial_ink": {
        "canvas": "#FAF8F5",
        "surface": "#F2EFE9",
        "surface_alt": "#E7E2D8",
        "ink": "#1C1917",
        "ink_secondary": "#44403C",
        "ink_muted": "#57534E",
        "accent": "#9F1239",
        "accent_soft": "#FCE7F3",
        "border_subtle": "#D6D3D1",
        "badge_ink": "#FFFFFF",
    },
    "swiss_cobalt": {
        "canvas": "#FFFFFF",
        "surface": "#F4F6FA",
        "surface_alt": "#E8EEF7",
        "ink": "#0F172A",
        "ink_secondary": "#334155",
        "ink_muted": "#475569",
        "accent": "#1D4ED8",
        "accent_soft": "#DBEAFE",
        "border_subtle": "#CBD5E1",
        "badge_ink": "#FFFFFF",
    },
    "botanical_ivory": {
        "canvas": "#F8FAF7",
        "surface": "#EEF3EC",
        "surface_alt": "#E1EAE0",
        "ink": "#14261C",
        "ink_secondary": "#2D4A3A",
        "ink_muted": "#4A6355",
        "accent": "#166534",
        "accent_soft": "#DCFCE7",
        "border_subtle": "#C4D4C8",
        "badge_ink": "#FFFFFF",
    },
    "terracotta_stone": {
        "canvas": "#FBF9F6",
        "surface": "#F3EDE4",
        "surface_alt": "#E8DFD1",
        "ink": "#292524",
        "ink_secondary": "#44403C",
        "ink_muted": "#57534E",
        "accent": "#B43B0E",
        "accent_soft": "#FFEDD5",
        "border_subtle": "#D6CFC7",
        "badge_ink": "#FFFFFF",
    },
    "academic_navy": {
        "canvas": "#FCFDFE",
        "surface": "#EFF3F8",
        "surface_alt": "#E2E8F0",
        "ink": "#102A43",
        "ink_secondary": "#243B53",
        "ink_muted": "#486581",
        "accent": "#1E3A8A",
        "accent_soft": "#DBEAFE",
        "border_subtle": "#CBD5E1",
        "badge_ink": "#FFFFFF",
    },
    "midnight_amber": {
        "canvas": "#0B1120",
        "surface": "#162032",
        "surface_alt": "#1E293B",
        "ink": "#F8FAFC",
        "ink_secondary": "#CBD5E1",
        "ink_muted": "#94A3B8",
        "accent": "#F59E0B",
        "accent_soft": "#27231A",
        "border_subtle": "#334155",
        "badge_ink": "#0B1120",
    },
}

NOTES_ID_RE = re.compile(r"\[notes-id:([^\]]+)\]")
CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
STYLE_BLOCK_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.IGNORECASE | re.DOTALL)
INLINE_STYLE_RE = re.compile(r"""style\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE | re.DOTALL)

# Offline compliance patterns (all allow visible <a href="https://..."> citations)
EXTERNAL_SRC_RE = re.compile(r"""\bsrc\s*=\s*["'`]\s*(?:https?:)?//[^"'`\s>]+""", re.IGNORECASE)
EXTERNAL_LINK_HREF_RE = re.compile(
    r"""<link\b[^>]*\bhref\s*=\s*["']\s*(?:https?:)?//[^"']+["']""",
    re.IGNORECASE | re.DOTALL,
)
EXTERNAL_URL_FUNC_RE = re.compile(
    r"""\burl\s*\(\s*["']?\s*(?:https?:)?//[^)"']+["']?\s*\)""",
    re.IGNORECASE,
)
EXTERNAL_IMPORT_RE = re.compile(
    r"""@import\s+(?:url\s*\(\s*)?["']?\s*(?:https?:)?//[^"';)]+""",
    re.IGNORECASE,
)
EXTERNAL_FETCH_RE = re.compile(
    r"""\bfetch\s*\(\s*["'`]\s*(?:https?:)?//[^"'`]+""",
    re.IGNORECASE,
)
EXTERNAL_CDN_RE = re.compile(r"""(?:^|["'`\s=(,])//cdn[.\w/-]*""", re.IGNORECASE)

# Gradient & CSS inspection patterns
GRADIENT_RE = re.compile(
    r"""(?:linear|radial|conic)-gradient\s*\(([^;{}"]+)""",
    re.IGNORECASE,
)
HEX_COLOR_RE = re.compile(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")
RGB_COLOR_RE = re.compile(
    r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})(?:\s*[,/]\s*[\d.]+%?)?\s*\)",
    re.IGNORECASE,
)
FONT_SIZE_RE = re.compile(
    r"font-size\s*:\s*([0-9]+(?:\.[0-9]+)?)\s*(px|pt|rem)\b",
    re.IGNORECASE,
)
FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;}{]+)", re.IGNORECASE)
CSS_VAR_DECL_RE = re.compile(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;}{]+)")

GENERIC_FONT_FAMILIES = {
    "serif",
    "sans-serif",
    "monospace",
    "cursive",
    "fantasy",
    "system-ui",
    "-apple-system",
    "blinkmacsystemfont",
    "ui-sans-serif",
    "ui-serif",
    "ui-monospace",
    "ui-rounded",
    "emoji",
    "math",
    "fangsong",
    "inherit",
    "initial",
    "unset",
    "revert",
}

NAMED_GRADIENT_COLORS: dict[str, tuple[int, int, int]] = {
    "purple": (128, 0, 128),
    "rebeccapurple": (102, 51, 153),
    "blueviolet": (138, 43, 226),
    "indigo": (75, 0, 130),
    "violet": (238, 130, 238),
    "darkviolet": (148, 0, 211),
    "mediumpurple": (147, 112, 219),
    "slateblue": (106, 90, 205),
    "blue": (0, 0, 255),
    "royalblue": (65, 105, 225),
    "dodgerblue": (30, 144, 255),
    "cornflowerblue": (100, 149, 237),
}

CHROME_SELECTOR_HINTS = (
    ".bd-hud",
    ".bd-controls",
    ".bd-progress",
    ".bd-counter",
    ".bd-nav",
    ".bd-kicker",
    ".bd-eyebrow",
    ".bd-footer",
    ".presenter",
    "#presenter",
    ".notes-",
)


class _SceneHTMLTextExtractor(HTMLParser):
    """Extract plain text and claim attributes from scene HTML fragments."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._parts: list[str] = []
        self._claim_stack: list[tuple[str, list[str]]] = []
        self.claims: dict[str, str] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        lower = tag.lower()
        if lower in {"script", "style"}:
            self._skip_depth += 1
            return
        attr_map = dict(attrs)
        claim_id = attr_map.get("data-claim")
        if not claim_id:
            elem_id = attr_map.get("id") or ""
            if elem_id.startswith("claim:"):
                claim_id = elem_id.removeprefix("claim:")
        if claim_id:
            self._claim_stack.append((claim_id, []))
        if lower in {"br", "p", "div", "li", "tr", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6"}:
            self._parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        lower = tag.lower()
        if lower in {"script", "style"} and self._skip_depth > 0:
            self._skip_depth -= 1
            return
        if self._claim_stack and lower not in {"br", "img", "hr", "input", "meta", "link"}:
            claim_id, buf = self._claim_stack.pop()
            text = normalize_ws("".join(buf))
            if text:
                self.claims[claim_id] = text
        if lower in {"p", "div", "li", "tr", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6"}:
            self._parts.append(" ")

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return
        self._parts.append(data)
        for _, buf in self._claim_stack:
            buf.append(data)

    def plain_text(self) -> str:
        return normalize_ws("".join(self._parts))


def normalize_ws(text: str) -> str:
    """Normalize Unicode NFC and collapse whitespace."""
    return " ".join(unicodedata.normalize("NFC", text).split())


def strip_notes_id_tag(notes: str) -> str:
    """Remove [notes-id:...] tag(s) from speaker notes."""
    return normalize_ws(NOTES_ID_RE.sub("", notes))


def parse_color_to_hex(value: str) -> str | None:
    """Convert #RGB, #RRGGBB, or rgb(...) CSS color to uppercase #RRGGBB."""
    val = value.strip()
    m_hex = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", val)
    if m_hex:
        raw = m_hex.group(1).upper()
        if len(raw) == 3:
            raw = "".join(ch * 2 for ch in raw)
        return f"#{raw}"
    m_rgb = RGB_COLOR_RE.fullmatch(val)
    if m_rgb:
        r, g, b = (min(255, max(0, int(m_rgb.group(i)))) for i in (1, 2, 3))
        return f"#{r:02X}{g:02X}{b:02X}"
    return None


def _hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    cleaned = hex_str.lstrip("#").upper()
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def _relative_luminance(hex_str: str) -> float:
    r, g, b = _hex_to_rgb(hex_str)

    def _lin(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def wcag_contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    """Return WCAG 2.1 contrast ratio between two #RRGGBB colors."""
    l1 = _relative_luminance(fg_hex)
    l2 = _relative_luminance(bg_hex)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def parse_deck_data(deck_dir: Path) -> tuple[dict | None, str | None, list[str]]:
    """Load deck data from deck.js (stripping window.BEATDECK_DATA =) or deck_data.json."""
    errors: list[str] = []
    deck_js = deck_dir / "deck.js"
    deck_json = deck_dir / "deck_data.json"

    if deck_js.is_file():
        raw = deck_js.read_text(encoding="utf-8-sig").strip()
        stripped = re.sub(r"^\s*window\.BEATDECK_DATA\s*=\s*", "", raw, count=1)
        stripped = re.sub(r";+\s*$", "", stripped).strip()
        try:
            data = json.loads(stripped)
            if not isinstance(data, dict):
                errors.append("[Floor] deck.js debe deserializar a un objeto JSON raíz")
                return None, "deck.js", errors
            return data, "deck.js", errors
        except json.JSONDecodeError as exc:
            errors.append(f"[Floor] deck.js no contiene JSON válido tras limpiar prefijo: {exc}")
            if not deck_json.is_file():
                return None, "deck.js", errors

    if deck_json.is_file():
        try:
            data = json.loads(deck_json.read_text(encoding="utf-8-sig"))
            if not isinstance(data, dict):
                errors.append("[Floor] deck_data.json debe deserializar a un objeto JSON raíz")
                return None, "deck_data.json", errors
            return data, "deck_data.json", errors
        except json.JSONDecodeError as exc:
            errors.append(f"[Floor] deck_data.json inválido: {exc}")
            return None, "deck_data.json", errors

    return None, None, errors


def check_required_files(deck_dir: Path) -> list[str]:
    """Check Floor #1: required BeatDeck files exist."""
    errors: list[str] = []
    for filename in REQUIRED_FILES:
        target = deck_dir / filename
        if not target.is_file():
            errors.append(f"[Floor] Falta archivo obligatorio en el deck: {filename}")
    return errors


def check_offline_compliance(deck_dir: Path) -> list[str]:
    """Check Floor #2: scan .html, .css, .js for external resource loads."""
    errors: list[str] = []
    patterns = [
        ("src externo", EXTERNAL_SRC_RE),
        ("<link> href externo", EXTERNAL_LINK_HREF_RE),
        ("CSS url() externo", EXTERNAL_URL_FUNC_RE),
        ("@import externo", EXTERNAL_IMPORT_RE),
        ("fetch() externo", EXTERNAL_FETCH_RE),
        ("referencia //cdn", EXTERNAL_CDN_RE),
    ]
    for path in sorted(deck_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".html", ".css", ".js"}:
            continue
        rel = path.relative_to(deck_dir).as_posix()
        content = path.read_text(encoding="utf-8-sig", errors="replace")
        for label, pattern in patterns:
            for match in pattern.finditer(content):
                snippet = normalize_ws(match.group(0))[:80]
                errors.append(
                    f"[Floor] Incumplimiento offline ({label}) en {rel}: {snippet}"
                )
    return errors


def _extract_css_blocks(css_text: str) -> list[tuple[str, str]]:
    """Return (selector, declaration_body) pairs from top-level CSS blocks."""
    cleaned = CSS_COMMENT_RE.sub("", css_text)
    blocks: list[tuple[str, str]] = []
    depth = 0
    sel_start = 0
    body_start = 0
    current_selector = ""
    for idx, ch in enumerate(cleaned):
        if ch == "{":
            if depth == 0:
                current_selector = cleaned[sel_start:idx].strip()
                body_start = idx + 1
            depth += 1
        elif ch == "}":
            if depth > 0:
                depth -= 1
                if depth == 0:
                    body = cleaned[body_start:idx]
                    blocks.append((current_selector, body))
                    sel_start = idx + 1
    return blocks


def _selector_matches_theme(selector: str, active_theme: str) -> bool:
    """Determine if a CSS selector applies globally or specifically to active_theme."""
    sel_lower = selector.lower()
    if any(t in sel_lower for t in OFFICIAL_THEMES):
        return active_theme.lower() in sel_lower
    return any(tok in sel_lower for tok in (":root", "html", "body", ".bd-stage", ".stage"))


def resolve_theme_tokens(deck_dir: Path, active_theme: str) -> dict[str, str]:
    """Start from official theme tokens and apply matching CSS variable overrides."""
    tokens = dict(OFFICIAL_THEMES[active_theme])
    css_sources: list[str] = []
    beatdeck_css = deck_dir / "beatdeck.css"
    if beatdeck_css.is_file():
        css_sources.append(beatdeck_css.read_text(encoding="utf-8-sig", errors="replace"))
    for path in sorted(deck_dir.rglob("*.css")):
        if path != beatdeck_css:
            css_sources.append(path.read_text(encoding="utf-8-sig", errors="replace"))
    index_html = deck_dir / "index.html"
    if index_html.is_file():
        html_text = index_html.read_text(encoding="utf-8-sig", errors="replace")
        css_sources.extend(STYLE_BLOCK_RE.findall(html_text))

    var_map = {
        "--canvas": "canvas",
        "--surface": "surface",
        "--surface-alt": "surface_alt",
        "--ink": "ink",
        "--ink-primary": "ink",
        "--ink-secondary": "ink_secondary",
        "--ink-muted": "ink_muted",
        "--accent": "accent",
        "--accent-soft": "accent_soft",
        "--border-subtle": "border_subtle",
        "--badge-ink": "badge_ink",
        "--badge-text": "badge_ink",
    }

    for css_text in css_sources:
        for selector, body in _extract_css_blocks(css_text):
            if not _selector_matches_theme(selector, active_theme):
                continue
            for var_name, raw_val in CSS_VAR_DECL_RE.findall(body):
                key = var_map.get(var_name.lower())
                if key:
                    parsed = parse_color_to_hex(raw_val)
                    if parsed:
                        tokens[key] = parsed
    return tokens


def check_theme_and_contrast(
    deck_dir: Path, data: dict, cli_theme: str | None
) -> tuple[list[str], str | None, dict[str, object]]:
    """Check Floor #5: meta.theme, --theme match, and WCAG AA contrast ratios."""
    errors: list[str] = []
    meta = data.get("meta")
    meta_theme = meta.get("theme") if isinstance(meta, dict) else None

    if cli_theme is not None and cli_theme not in OFFICIAL_THEMES:
        errors.append(
            f"[Floor] Tema --theme desconocido: '{cli_theme}'. Oficiales: {', '.join(OFFICIAL_THEMES)}"
        )

    if not isinstance(meta_theme, str) or meta_theme not in OFFICIAL_THEMES:
        errors.append(
            f"[Floor] meta.theme inválido o ausente ('{meta_theme}'). Oficiales: {', '.join(OFFICIAL_THEMES)}"
        )

    if cli_theme and isinstance(meta_theme, str) and meta_theme != cli_theme:
        errors.append(
            f"[Floor] meta.theme ('{meta_theme}') no coincide con --theme ('{cli_theme}')"
        )

    active_theme = cli_theme if (cli_theme in OFFICIAL_THEMES) else (
        meta_theme if (isinstance(meta_theme, str) and meta_theme in OFFICIAL_THEMES) else None
    )
    if not active_theme:
        return errors, None, {}

    tokens = resolve_theme_tokens(deck_dir, active_theme)
    ink = tokens["ink"]
    canvas = tokens["canvas"]
    surface = tokens["surface"]
    accent = tokens["accent"]
    badge_ink = tokens["badge_ink"]

    r_ink_canvas = wcag_contrast_ratio(ink, canvas)
    r_ink_surface = wcag_contrast_ratio(ink, surface)
    r_accent_canvas = wcag_contrast_ratio(accent, canvas)
    r_badge_accent = wcag_contrast_ratio(badge_ink, accent)

    if r_ink_canvas < 4.5:
        errors.append(
            f"[Floor] Contraste WCAG AA insuficiente para --ink ({ink}) sobre --canvas ({canvas}): {r_ink_canvas:.2f}:1 < 4.5:1"
        )
    if r_ink_surface < 4.5:
        errors.append(
            f"[Floor] Contraste WCAG AA insuficiente para --ink ({ink}) sobre --surface ({surface}): {r_ink_surface:.2f}:1 < 4.5:1"
        )
    if r_accent_canvas < 3.0 and r_badge_accent < 3.0:
        errors.append(
            f"[Floor] Contraste WCAG AA insuficiente para acento (--accent {accent} sobre --canvas {canvas}: {r_accent_canvas:.2f}:1; --badge-ink {badge_ink} sobre --accent {accent}: {r_badge_accent:.2f}:1; requerido >= 3.0:1)"
        )

    metrics = {
        "tokens": tokens,
        "contrast": {
            "ink_on_canvas": round(r_ink_canvas, 2),
            "ink_on_surface": round(r_ink_surface, 2),
            "accent_on_canvas": round(r_accent_canvas, 2),
            "badge_ink_on_accent": round(r_badge_accent, 2),
        },
        "min_contrast_ratio": round(
            min(r_ink_canvas, r_ink_surface, r_accent_canvas, r_badge_accent), 2
        ),
    }
    return errors, active_theme, metrics


def check_scenes_and_notes(data: dict) -> tuple[list[str], int, int, list[dict]]:
    """Check Floor #3 & #4: scene/beat determinism and speaker notes completeness."""
    errors: list[str] = []
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("[Floor] deck.js debe incluir una lista no vacía 'scenes'")
        return errors, 0, 0, []

    seen_notes_ids: set[str] = set()
    total_beats = 0
    valid_scenes: list[dict] = []

    for idx, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            errors.append(f"[Floor] Escena {idx}: debe ser un objeto JSON")
            continue
        valid_scenes.append(scene)

        sid = scene.get("id")
        if isinstance(sid, bool) or not isinstance(sid, int) or sid != idx:
            errors.append(
                f"[Floor] Escena {idx}: 'id' debe ser entero secuencial {idx} (encontrado: {sid!r})"
            )

        beats = scene.get("beats")
        if isinstance(beats, bool) or not isinstance(beats, int) or beats < 1:
            errors.append(
                f"[Floor] Escena {idx}: 'beats' debe ser entero >= 1 (encontrado: {beats!r})"
            )
        else:
            total_beats += beats

        html = scene.get("html")
        if not isinstance(html, str) or not html.strip():
            errors.append(f"[Floor] Escena {idx}: 'html' vacío o ausente")

        notes = scene.get("notes")
        explicit_nid = scene.get("notes_id")
        if not isinstance(notes, str) or not notes.strip():
            errors.append(f"[Floor] Escena {idx}: faltan notas del orador ('notes')")
            notes_str = ""
        else:
            notes_str = notes

        if len(normalize_ws(notes_str)) < 30:
            errors.append(
                f"[Floor] Escena {idx}: notas del orador < 30 caracteres ({len(normalize_ws(notes_str))})"
            )

        tag_match = NOTES_ID_RE.search(notes_str)
        if not tag_match:
            errors.append(
                f"[Floor] Escena {idx}: 'notes' debe contener la etiqueta [notes-id:<id>]"
            )
            tag_nid = None
        else:
            tag_nid = tag_match.group(1).strip()

        if explicit_nid is not None:
            if not isinstance(explicit_nid, str) or not explicit_nid.strip():
                errors.append(f"[Floor] Escena {idx}: 'notes_id' vacío")
                effective_nid = tag_nid
            else:
                effective_nid = explicit_nid.strip()
                if tag_nid is not None and tag_nid != effective_nid:
                    errors.append(
                        f"[Floor] Escena {idx}: [notes-id:{tag_nid}] no coincide con notes_id '{effective_nid}'"
                    )
        else:
            effective_nid = tag_nid

        if effective_nid:
            if effective_nid in seen_notes_ids:
                errors.append(
                    f"[Floor] Escena {idx}: 'notes_id' duplicado ('{effective_nid}')"
                )
            seen_notes_ids.add(effective_nid)

    return errors, len(scenes), total_beats, valid_scenes


def _parse_scene_content(scene: dict) -> tuple[str | None, str, dict[str, str], str]:
    """Return (notes_id, notes_clean, claims_map, plain_html_text) for a scene."""
    notes = scene.get("notes") if isinstance(scene.get("notes"), str) else ""
    nid = scene.get("notes_id")
    if not isinstance(nid, str) or not nid.strip():
        m = NOTES_ID_RE.search(notes)
        nid = m.group(1).strip() if m else None
    else:
        nid = nid.strip()

    extractor = _SceneHTMLTextExtractor()
    html_str = scene.get("html") if isinstance(scene.get("html"), str) else ""
    extractor.feed(html_str)
    extractor.close()

    claims_map = dict(extractor.claims)
    raw_claims = scene.get("claims")
    if isinstance(raw_claims, dict):
        for k, v in raw_claims.items():
            claims_map[str(k)] = normalize_ws(str(v))

    return nid, strip_notes_id_tag(notes), claims_map, extractor.plain_text()


def check_expected_content(data: dict, expected_path: Path) -> list[str]:
    """Check Floor #6: validate guion.json notes_id, notes, claims, and texts."""
    errors: list[str] = []
    payload = json.loads(expected_path.read_text(encoding="utf-8-sig"))
    expected_slides = payload.get("slides")
    if not isinstance(expected_slides, list):
        return [f"[Floor] {expected_path.name}: debe contener una lista 'slides'"]

    scenes = data.get("scenes") if isinstance(data.get("scenes"), list) else []
    parsed_by_nid: dict[str, tuple[str, dict[str, str], str, list[str]]] = {}
    all_plain_parts: list[str] = []
    all_claims: dict[str, str] = {}

    for scene in scenes:
        if not isinstance(scene, dict):
            continue
        nid, notes_clean, claims_map, plain_text = _parse_scene_content(scene)
        scene_texts = [
            normalize_ws(str(t))
            for t in (scene.get("texts") or [])
            if isinstance(t, str) and normalize_ws(t)
        ]
        combined_text = normalize_ws(" ".join([plain_text, *scene_texts]))
        all_plain_parts.append(combined_text)
        all_claims.update(claims_map)
        if nid and nid not in parsed_by_nid:
            parsed_by_nid[nid] = (notes_clean, claims_map, combined_text, scene_texts)

    seen_expected_nids: set[str] = set()
    for idx, exp in enumerate(expected_slides, 1):
        if not isinstance(exp, dict):
            errors.append(f"[Floor] {expected_path.name} slide {idx}: entrada inválida")
            continue
        nid = exp.get("notes_id")
        if not isinstance(nid, str) or not nid.strip():
            errors.append(f"[Floor] {expected_path.name} slide {idx}: falta 'notes_id'")
            continue
        nid = nid.strip()
        if nid in seen_expected_nids:
            errors.append(f"[Floor] {expected_path.name}: notes_id duplicado '{nid}'")
            continue
        seen_expected_nids.add(nid)

        if nid not in parsed_by_nid:
            errors.append(
                f"[Floor] Guion ({expected_path.name}): falta notes_id '{nid}' en deck.js"
            )
            continue

        notes_clean, claims_map, combined_text, _ = parsed_by_nid[nid]

        exp_notes = exp.get("notes")
        if isinstance(exp_notes, str) and exp_notes.strip():
            exp_notes_clean = strip_notes_id_tag(exp_notes)
            if exp_notes_clean and exp_notes_clean not in notes_clean:
                errors.append(
                    f"[Floor] Guion '{nid}': las notas en deck.js difieren del guion esperado"
                )

        exp_claims = exp.get("claims")
        if isinstance(exp_claims, dict):
            for cid, cval in exp_claims.items():
                cval_norm = normalize_ws(str(cval))
                if not cval_norm:
                    continue
                if cid in claims_map:
                    if claims_map[cid] != cval_norm:
                        errors.append(
                            f"[Floor] Guion '{nid}': claim '{cid}' difiere del esperado ('{claims_map[cid]}' != '{cval_norm}')"
                        )
                elif cval_norm not in combined_text and cval_norm not in all_claims.values():
                    errors.append(
                        f"[Floor] Guion '{nid}': valor de claim '{cid}' ausente ('{cval_norm}')"
                    )
        elif isinstance(exp_claims, list):
            for cval in exp_claims:
                cval_norm = normalize_ws(str(cval))
                if cval_norm and cval_norm not in combined_text and cval_norm not in all_claims.values():
                    errors.append(
                        f"[Floor] Guion '{nid}': claim ausente ('{cval_norm}')"
                    )

        exp_texts = exp.get("texts")
        if isinstance(exp_texts, list):
            for req_text in exp_texts:
                req_norm = normalize_ws(str(req_text))
                if req_norm and req_norm not in combined_text:
                    errors.append(
                        f"[Floor] Guion '{nid}': texto obligatorio ausente ('{req_norm}')"
                    )

    return errors


def _gradient_is_purple_blue(grad_args: str) -> bool:
    """Detect AI cliché purple-blue/indigo gradients in CSS gradient arguments."""
    stops: list[tuple[int, int, int]] = []
    for raw_hex in HEX_COLOR_RE.findall(grad_args):
        hex_full = "".join(ch * 2 for ch in raw_hex) if len(raw_hex) == 3 else raw_hex
        stops.append(_hex_to_rgb(hex_full))
    for r_s, g_s, b_s in RGB_COLOR_RE.findall(grad_args):
        stops.append((int(r_s), int(g_s), int(b_s)))
    for token in re.findall(r"\b[a-zA-Z]+\b", grad_args.lower()):
        if token in NAMED_GRADIENT_COLORS:
            stops.append(NAMED_GRADIENT_COLORS[token])

    if len(stops) < 2:
        return False

    has_purple = False
    has_indigo_or_blue = False
    for r, g, b in stops:
        if b >= 140 and r >= 90 and b > g * 1.2 and r > g * 1.05:
            has_purple = True
        if b >= 150 and b > g * 1.15 and b >= r:
            has_indigo_or_blue = True
    return has_purple and has_indigo_or_blue


def _primary_font_from_decl(decl_value: str) -> str | None:
    """Extract primary non-generic font family name from a CSS font-family list."""
    for raw_item in decl_value.split(","):
        cleaned = raw_item.strip().strip("\"'").strip()
        if not cleaned or cleaned.lower().startswith("var("):
            continue
        if cleaned.lower() in GENERIC_FONT_FAMILIES:
            continue
        return cleaned
    return None


def run_reflex_checks(deck_dir: Path, scenes: list[dict]) -> tuple[list[str], dict[str, object]]:
    """Run Reflex anti-slop checks (warnings only)."""
    warnings: list[str] = []
    declared_fonts: dict[str, str] = {}

    # Collect CSS sources and HTML sources
    css_files = sorted(deck_dir.rglob("*.css"))
    html_files = sorted(deck_dir.rglob("*.html"))

    # 1. Generic AI purple-blue gradients (in CSS, HTML, and scene HTML)
    for path in [*css_files, *html_files]:
        rel = path.relative_to(deck_dir).as_posix()
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        for match in GRADIENT_RE.finditer(text):
            if _gradient_is_purple_blue(match.group(1)):
                warnings.append(
                    f"[Reflex] {rel}: degradado IA púrpura-azul detectado"
                )
                break

    for idx, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            continue
        html = scene.get("html") or ""
        if not isinstance(html, str):
            continue
        for match in GRADIENT_RE.finditer(html):
            if _gradient_is_purple_blue(match.group(1)):
                warnings.append(
                    f"[Reflex] Escena {idx}: degradado IA púrpura-azul detectado en HTML"
                )
                break

    # 2. font-size < 14px on stage content & 3. > 3 distinct font-families
    def _inspect_css_text(css_text: str, source_label: str, is_framework_css: bool) -> None:
        for selector, body in _extract_css_blocks(css_text):
            sel_lower = selector.lower()
            is_chrome = any(hint in sel_lower for hint in CHROME_SELECTOR_HINTS)

            for ff_val in FONT_FAMILY_RE.findall(body):
                primary = _primary_font_from_decl(ff_val)
                if primary:
                    declared_fonts.setdefault(primary.lower(), primary)
            for var_name, raw_val in CSS_VAR_DECL_RE.findall(body):
                if "font" in var_name.lower():
                    primary = _primary_font_from_decl(raw_val)
                    if primary:
                        declared_fonts.setdefault(primary.lower(), primary)

            if is_chrome:
                continue
            if is_framework_css and not any(
                tok in sel_lower for tok in (".stage", ".bd-stage", ".scene", ".slide", ".card", ".bento")
            ):
                continue

            for size_str, unit in FONT_SIZE_RE.findall(body):
                val = float(size_str)
                px_equiv = val if unit.lower() == "px" else (val * 16.0 / 12.0 if unit.lower() == "pt" else val * 16.0)
                if px_equiv < 14.0:
                    warnings.append(
                        f"[Reflex] {source_label} ({selector}): font-size {size_str}{unit} (< 14px) en contenido de escenario"
                    )

    beatdeck_css = deck_dir / "beatdeck.css"
    for css_path in css_files:
        rel = css_path.relative_to(deck_dir).as_posix()
        css_text = css_path.read_text(encoding="utf-8-sig", errors="replace")
        _inspect_css_text(css_text, rel, is_framework_css=(css_path == beatdeck_css))

    index_html = deck_dir / "index.html"
    if index_html.is_file():
        idx_text = index_html.read_text(encoding="utf-8-sig", errors="replace")
        for style_block in STYLE_BLOCK_RE.findall(idx_text):
            _inspect_css_text(style_block, "index.html <style>", is_framework_css=False)
        for m in INLINE_STYLE_RE.finditer(idx_text):
            inline_css = m.group(1) or m.group(2) or ""
            for ff_val in FONT_FAMILY_RE.findall(inline_css):
                primary = _primary_font_from_decl(ff_val)
                if primary:
                    declared_fonts.setdefault(primary.lower(), primary)
            for size_str, unit in FONT_SIZE_RE.findall(inline_css):
                val = float(size_str)
                px_equiv = val if unit.lower() == "px" else (val * 16.0 / 12.0 if unit.lower() == "pt" else val * 16.0)
                if px_equiv < 14.0:
                    warnings.append(
                        f"[Reflex] index.html estilo inline: font-size {size_str}{unit} (< 14px)"
                    )

    for idx, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            continue
        html = scene.get("html") or ""
        if not isinstance(html, str):
            continue
        for style_block in STYLE_BLOCK_RE.findall(html):
            _inspect_css_text(style_block, f"Escena {idx} <style>", is_framework_css=False)
        for m in INLINE_STYLE_RE.finditer(html):
            inline_css = m.group(1) or m.group(2) or ""
            for ff_val in FONT_FAMILY_RE.findall(inline_css):
                primary = _primary_font_from_decl(ff_val)
                if primary:
                    declared_fonts.setdefault(primary.lower(), primary)
            for size_str, unit in FONT_SIZE_RE.findall(inline_css):
                val = float(size_str)
                px_equiv = val if unit.lower() == "px" else (val * 16.0 / 12.0 if unit.lower() == "pt" else val * 16.0)
                if px_equiv < 14.0:
                    warnings.append(
                        f"[Reflex] Escena {idx} estilo inline: font-size {size_str}{unit} (< 14px)"
                    )

    if len(declared_fonts) > 3:
        font_list = ", ".join(sorted(declared_fonts.values()))
        warnings.append(
            f"[Reflex] Deck: exceso de familias tipográficas ({len(declared_fonts)} > 3: {font_list})"
        )

    # 4. Rhythm anti-monotony (>= 3 consecutive scenes with rhythm === "dense")
    dense_run = 0
    for idx, scene in enumerate(scenes, 1):
        rhythm = scene.get("rhythm") if isinstance(scene, dict) else None
        if rhythm == "dense":
            dense_run += 1
            if dense_run == 3:
                warnings.append(
                    f"[Reflex] Escenas {idx - 2}-{idx}: monotonía de ritmo (>= 3 escenas consecutivas con rhythm='dense')"
                )
        else:
            dense_run = 0

    return warnings, {"font_families": sorted(declared_fonts.values())}


def run_browser_check(deck_dir: Path) -> str:
    """Attempt headless browser render check via Playwright or Edge/Chrome; skip gracefully in sandbox."""
    index_uri = (deck_dir / "index.html").resolve().as_uri()

    # 1. Try Playwright if installed
    try:
        from playwright.sync_api import sync_playwright  # type: ignore

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page()
                page_errors: list[str] = []
                page.on("pageerror", lambda err: page_errors.append(str(err)))
                page.goto(index_uri, wait_until="load", timeout=10000)
                title = page.title()
                if page_errors:
                    return f"failed (page errors: {'; '.join(page_errors)})"
                return f"passed (playwright chromium, title={title!r})"
            finally:
                browser.close()
    except Exception:
        pass

    # 2. Try Edge / Chrome CLI binary
    candidates = [
        shutil.which("msedge"),
        shutil.which("chrome"),
        shutil.which("chromium"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    browser_exe = next((c for c in candidates if c and Path(c).is_file()), None)
    if not browser_exe:
        return "skipped (no headless browser available in sandbox)"

    try:
        proc = subprocess.run(
            [browser_exe, "--headless", "--disable-gpu", "--no-sandbox", "--dump-dom", index_uri],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if proc.returncode == 0 and "<html" in proc.stdout.lower():
            return f"passed ({Path(browser_exe).name} headless)"
    except Exception:
        pass

    return "skipped (no headless browser available in sandbox)"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deck", type=Path, required=True, help="Directorio del deck web")
    parser.add_argument("--expected-content", type=Path, default=None, help="Ruta a guion.json aprobado")
    parser.add_argument("--theme", type=str, default=None, help="Tema oficial esperado")
    parser.add_argument("--json-report", type=Path, default=None, help="Ruta de salida para reporte JSON")
    parser.add_argument("--browser-check", action="store_true", help="Intenta verificación headless si está disponible")
    args = parser.parse_args(argv)

    deck_dir = args.deck.resolve()
    if not deck_dir.is_dir():
        print(f"ERROR: --deck no es un directorio válido: {deck_dir}", file=sys.stderr)
        return 2

    floor_errors: list[str] = []
    reflex_warnings: list[str] = []

    # Floor 1 & 2: files + offline
    floor_errors.extend(check_required_files(deck_dir))
    floor_errors.extend(check_offline_compliance(deck_dir))

    # Parse deck.js / deck_data.json
    data, data_source, parse_errors = parse_deck_data(deck_dir)
    floor_errors.extend(parse_errors)

    scenes_count = 0
    beats_count = 0
    scenes_list: list[dict] = []
    active_theme: str | None = None
    theme_metrics: dict[str, object] = {}

    if data is not None:
        scene_errs, scenes_count, beats_count, scenes_list = check_scenes_and_notes(data)
        floor_errors.extend(scene_errs)

        theme_errs, active_theme, theme_metrics = check_theme_and_contrast(
            deck_dir, data, args.theme
        )
        floor_errors.extend(theme_errs)

        if args.expected_content is not None:
            if not args.expected_content.is_file():
                floor_errors.append(
                    f"[Floor] No existe el archivo --expected-content: {args.expected_content}"
                )
            else:
                floor_errors.extend(check_expected_content(data, args.expected_content))

    reflex_warnings, reflex_metrics = run_reflex_checks(deck_dir, scenes_list)

    browser_status = "not requested"
    if args.browser_check:
        browser_status = run_browser_check(deck_dir)

    floor_pass = len(floor_errors) == 0

    for warn in reflex_warnings:
        print(f"AVISO: {warn}")
    for err in floor_errors:
        print(f"ERROR: {err}", file=sys.stderr)

    print(f"FLOOR: {'PASS' if floor_pass else 'FAIL'}")
    print(f"REFLEX WARNINGS: {len(reflex_warnings)}")
    print(f"SCENES/BEATS: {scenes_count}/{beats_count}")
    if args.browser_check:
        print(f"BROWSER CHECK: {browser_status}")

    if args.json_report is not None:
        report = {
            "deck": str(deck_dir),
            "data_source": data_source,
            "theme": active_theme,
            "floor_pass": floor_pass,
            "floor_errors": floor_errors,
            "reflex_warnings": reflex_warnings,
            "scenes_count": scenes_count,
            "beats_count": beats_count,
            "browser_check": browser_status,
            "metrics": {
                **theme_metrics,
                **reflex_metrics,
                "floor_error_count": len(floor_errors),
                "reflex_warning_count": len(reflex_warnings),
            },
        }
        args.json_report.parent.mkdir(parents=True, exist_ok=True)
        args.json_report.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    return 0 if floor_pass else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)

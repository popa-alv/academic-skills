"""Academic figure presets. Python 3.13+; matplotlib is optional for inspection."""

import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import sys

PRESETS = {
    "pdf_a": ("Libertinus Serif", "Latin Modern Roman", "CMU Serif", "DejaVu Serif", "Times New Roman"),
    "pdf_b": ("Times New Roman", "TeX Gyre Termes", "STIX Two Text", "STIXGeneral", "DejaVu Serif"),
    "latex_a": ("Latin Modern Roman", "CMU Serif", "DejaVu Serif", "Times New Roman"),
    "latex_b": ("Times New Roman", "TeX Gyre Termes", "STIX Two Text", "STIXGeneral", "DejaVu Serif"),
    "slides_light": ("Segoe UI", "Calibri", "DejaVu Sans"),
    "slides_dark": ("Segoe UI", "Calibri", "DejaVu Sans"),
}
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#F0E442", "#CC79A7", "#56B4E9", "#E69F00"]


def installed_fonts():
    """Return existing system fonts, plus bundled matplotlib fonts when available."""
    families = {}
    if os.name == "nt":
        import winreg
        font_dir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        registry_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts"
        for registry_root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                with winreg.OpenKey(registry_root, registry_path) as key:
                    for index in range(winreg.QueryInfoKey(key)[1]):
                        display, filename, _ = winreg.EnumValue(key, index)
                        if not isinstance(filename, str):
                            continue
                        font_path = Path(filename)
                        if not font_path.is_absolute():
                            font_path = font_dir / font_path
                        if font_path.is_file():
                            display = re.sub(r"\s*\((?:TrueType|OpenType)\)$", "", display)
                            for family in display.split(" & "):
                                families[family.casefold()] = family
            except FileNotFoundError:
                continue
    if importlib.util.find_spec("matplotlib") is not None:
        from matplotlib import font_manager
        for font in font_manager.fontManager.ttflist:
            if Path(font.fname).is_file():
                families[font.name.casefold()] = font.name
    return families


def resolve_font(preferred, fallbacks, available=None):
    available = installed_fonts() if available is None else available
    for candidate in (preferred, *fallbacks):
        actual = available.get(candidate.casefold())
        if actual:
            if candidate.casefold() != preferred.casefold():
                print(f"AVISO: fuente '{preferred}' ausente. Se usa '{actual}' como respaldo.", file=sys.stderr)
            return actual
    generic = "sans-serif" if any(candidate in PRESETS["slides_light"] for candidate in fallbacks) else "serif"
    print(f"AVISO: fuente '{preferred}' y respaldos ausentes. Se usa la familia genérica '{generic}'.", file=sys.stderr)
    return generic


def preset_config(name, preferred_font=None):
    candidates = PRESETS[name]
    preferred = preferred_font or candidates[0]
    family = resolve_font(preferred, candidates)
    dark = name == "slides_dark"
    background = "#0F172A" if dark else "#FFFFFF"
    foreground = "#F8FAFC" if dark else "#0F172A"
    return {
        "font.family": [family],
        "font.size": 11 if name.startswith("slides_") else 9,
        "mathtext.fontset": "cm" if name in ("pdf_a", "latex_a") else "stix",
        "text.usetex": False,
        "pdf.fonttype": 42,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "figure.facecolor": background,
        "axes.facecolor": background,
        "savefig.facecolor": background,
        "text.color": foreground,
        "axes.labelcolor": foreground,
        "axes.edgecolor": foreground,
        "xtick.color": foreground,
        "ytick.color": foreground,
        "grid.color": "#64748B" if dark else "#CBD5E1",
        "grid.alpha": 0.35,
        "axes.linewidth": 0.8,
        "lines.linewidth": 1.5,
        "legend.frameon": False,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }


def apply_style(name="latex_a", preferred_font=None):
    """Apply a preset when matplotlib exists and always return its configuration."""
    config = preset_config(name, preferred_font)
    if importlib.util.find_spec("matplotlib") is not None:
        import matplotlib
        matplotlib.rcParams.update(config)
    return config


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check-presets", action="store_true")
    mode.add_argument("--preset", choices=PRESETS)
    args = parser.parse_args(argv)
    available = importlib.util.find_spec("matplotlib") is not None
    names = list(PRESETS) if args.check_presets else [args.preset]
    configs = {name: apply_style(name) for name in names}
    print(json.dumps({"matplotlib": "available" if available else "unavailable", "presets": configs}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ImportError, OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)

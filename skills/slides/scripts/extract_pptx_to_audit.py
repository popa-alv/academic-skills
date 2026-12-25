"""Extract verbatim slide content from a PPTX into JSON or Markdown audit output.

Requires python-pptx >= 1.0.2.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import zipfile

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.exc import PackageNotFoundError


def _clean_verbatim(text: str) -> str:
    """Normalize PowerPoint soft line breaks while preserving verbatim characters."""
    return text.replace("\x0b", "\n")


def _extract_text_frame(shape) -> str:
    """Extract verbatim paragraph text from a shape's text frame."""
    tf = shape.text_frame
    return _clean_verbatim("\n".join(p.text for p in tf.paragraphs))


def _iter_shapes_recursive(shapes):
    """Yield leaf shapes in slide order, descending into GROUP shapes."""
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from _iter_shapes_recursive(shape.shapes)
        else:
            yield shape


def _extract_slide_data(slide, slide_index: int) -> dict:
    """Extract verbatim title, text shapes, tables, images, and notes for one slide."""
    title_shape = slide.shapes.title
    title_id = title_shape.shape_id if title_shape is not None else None
    title_text = (
        _extract_text_frame(title_shape)
        if title_shape is not None and title_shape.has_text_frame
        else ""
    )

    text_shapes: list[dict] = []
    tables: list[dict] = []
    images: list[dict] = []

    for shape in _iter_shapes_recursive(slide.shapes):
        if shape.has_table:
            rows = [
                [_clean_verbatim(cell.text) for cell in row.cells]
                for row in shape.table.rows
            ]
            tables.append(
                {
                    "shape_id": shape.shape_id,
                    "name": shape.name,
                    "rows": rows,
                }
            )
            continue

        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
            filename = None
            ext = None
            try:
                filename = shape.image.filename
                ext = shape.image.ext
            except (ValueError, AttributeError):
                pass
            display_name = filename or shape.name or f"image_{shape.shape_id}"
            images.append(
                {
                    "shape_id": shape.shape_id,
                    "name": shape.name,
                    "filename": filename,
                    "ext": ext,
                    "display_name": display_name,
                }
            )

        if shape.has_text_frame:
            raw_text = _extract_text_frame(shape)
            if raw_text.strip() or shape.shape_id == title_id:
                text_shapes.append(
                    {
                        "shape_id": shape.shape_id,
                        "name": shape.name,
                        "is_title": shape.shape_id == title_id,
                        "text": raw_text,
                    }
                )

    notes_text = ""
    if slide.has_notes_slide:
        frame = slide.notes_slide.notes_text_frame
        if frame is not None:
            notes_text = _clean_verbatim(frame.text)

    return {
        "slide_index": slide_index,
        "title": title_text,
        "text_shapes": text_shapes,
        "tables": tables,
        "image_count": len(images),
        "image_names": [img["display_name"] for img in images],
        "images": images,
        "notes": notes_text,
    }


def extract_presentation(pptx_path: Path) -> dict:
    """Extract structured verbatim audit payload from a .pptx file."""
    prs = Presentation(pptx_path)
    slides_data = [
        _extract_slide_data(slide, idx)
        for idx, slide in enumerate(prs.slides, 1)
    ]
    return {
        "pptx": str(pptx_path),
        "slide_count": len(slides_data),
        "slides": slides_data,
    }


def _md_cell(text: str) -> str:
    """Escape pipes and line breaks for Markdown table cells."""
    return text.replace("|", "\\|").replace("\r\n", "\n").replace("\n", "<br>")


def render_markdown(audit: dict) -> str:
    """Render structured audit dictionary as a Markdown audit table and verbatim detail."""
    lines: list[str] = [
        f"# Auditoría PPTX: `{Path(audit['pptx']).name}`",
        "",
        f"- **Total de diapositivas**: {audit['slide_count']}",
        "",
        "## Tabla Resumen de Auditoría",
        "",
        "| Slide | Title | Text Shapes | Tables | Images | Notes |",
        "|---:|---|---|---:|---|---|",
    ]

    for slide in audit["slides"]:
        idx = slide["slide_index"]
        title_cell = _md_cell(slide["title"] or "(sin título)")
        texts_summary = "<br>".join(
            f"[{_md_cell(s['name'])}] {_md_cell(s['text'])}"
            for s in slide["text_shapes"]
        ) or "—"
        tables_count = len(slide["tables"])
        images_cell = (
            f"{slide['image_count']} ({_md_cell(', '.join(slide['image_names']))})"
            if slide["image_count"] > 0
            else "0"
        )
        notes_cell = _md_cell(slide["notes"]) if slide["notes"].strip() else "—"
        lines.append(
            f"| {idx} | {title_cell} | {texts_summary} | {tables_count} | {images_cell} | {notes_cell} |"
        )

    lines.append("")
    lines.append("## Detalle Verbatim por Diapositiva")
    lines.append("")

    for slide in audit["slides"]:
        idx = slide["slide_index"]
        title_heading = slide["title"].replace("\n", " ").strip() or "(sin título)"
        lines.append(f"### Diapositiva {idx}: {title_heading}")
        lines.append("")

        lines.append("**Textos (`text_shapes`):**")
        if slide["text_shapes"]:
            for shape in slide["text_shapes"]:
                tag = " *(título)*" if shape["is_title"] else ""
                lines.append(f"- `{shape['name']}` (id `{shape['shape_id']}`){tag}:")
                lines.append("  ```text")
                for ln in shape["text"].splitlines() or [""]:
                    lines.append(f"  {ln}")
                lines.append("  ```")
        else:
            lines.append("- *(sin bloques de texto)*")
        lines.append("")

        lines.append("**Tablas nativas (`tables`):**")
        if slide["tables"]:
            for t_idx, table in enumerate(slide["tables"], 1):
                lines.append(f"- Tabla {t_idx} (`{table['name']}`, id `{table['shape_id']}`):")
                rows = table["rows"]
                if rows:
                    col_count = max(len(r) for r in rows)
                    header = [_md_cell(c) for c in rows[0]] + [""] * (col_count - len(rows[0]))
                    lines.append("  | " + " | ".join(header) + " |")
                    lines.append("  |" + "|".join(["---"] * col_count) + "|")
                    for row in rows[1:]:
                        padded = [_md_cell(c) for c in row] + [""] * (col_count - len(row))
                        lines.append("  | " + " | ".join(padded) + " |")
        else:
            lines.append("- *(sin tablas)*")
        lines.append("")

        lines.append(
            f"**Imágenes (`{slide['image_count']}`):** "
            + (", ".join(f"`{n}`" for n in slide["image_names"]) if slide["image_names"] else "*(ninguna)*")
        )
        lines.append("")

        lines.append("**Notas del orador (`notes`):**")
        if slide["notes"].strip():
            lines.append("```text")
            lines.append(slide["notes"])
            lines.append("```")
        else:
            lines.append("*(sin notas)*")
        lines.append("")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pptx", type=Path, required=True, help="Ruta al archivo .pptx")
    parser.add_argument("--out", type=Path, required=True, help="Ruta de salida (.json o .md)")
    parser.add_argument(
        "--format",
        choices=("json", "md"),
        default=None,
        help="Formato de salida (json o md; por defecto se infiere de --out)",
    )
    args = parser.parse_args(argv)

    if not args.pptx.is_file():
        print(f"ERROR: no existe el archivo PPTX: {args.pptx}", file=sys.stderr)
        return 2

    fmt = args.format
    if fmt is None:
        fmt = "md" if args.out.suffix.lower() == ".md" else "json"

    audit = extract_presentation(args.pptx)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        args.out.write_text(
            json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    else:
        args.out.write_text(render_markdown(audit), encoding="utf-8")

    print(f"EXTRACTED: {audit['slide_count']} slides -> {args.out} ({fmt})")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, zipfile.BadZipFile, PackageNotFoundError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)

#!/usr/bin/env python3
"""Auditor determinista de estilo academico (0 tokens LLM) e invarianza factual.

Analiza borradores Markdown (.md), fuentes LaTeX (.tex) y entregables PDF (.pdf)
excluyendo regiones protegidas (ecuaciones, tablas, codigo, citas literales, URLs
y seccion de referencias). Verifica ademas la conservacion exacta de cifras,
bloques matematicos, citas academicas y anclas ruta#seccion entre revisiones.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Taxonomia de 6 categorias / 18 patrones (ES + EN academico)
# Nota: Los espacios simples ' ' se normalizan al nivel de parrafo para capturar
# tambien frases partidas por salto de linea suave en Markdown o PDF.
# ---------------------------------------------------------------------------
PATTERNS: list[tuple[str, str, str, str]] = [
    # Cat 1: Inflacion lexica y grandilocuencia
    (
        "1_inflacion_lexica",
        "P1_muletilla_enfasis",
        "es",
        r"\b(?:cabe destacar|es importante se[nñ]alar|conviene subrayar|"
        r"resulta (?:fundamental|imperativo|crucial|imprescindible)|"
        r"en el panorama actual|en la era actual|en el contexto actual)\b",
    ),
    (
        "1_inflacion_lexica",
        "P1_muletilla_enfasis_en",
        "en",
        r"\b(?:it is worth noting|importantly|crucially|"
        r"in today'?s (?:landscape|era|world))\b",
    ),
    (
        "1_inflacion_lexica",
        "P2_metafora_grandilocuente",
        "es",
        r"\b(?:piedra angular|entramado complejo|hito crucial|"
        r"catalizador(?:es)?|paradigma transformador|testimonio vivo|"
        r"faro de)\b",
    ),
    (
        "1_inflacion_lexica",
        "P2_metafora_grandilocuente_en",
        "en",
        r"\b(?:delv(?:e|es|ed|ing)|pivotal|tapestry|testament|"
        r"beacon|watershed)\b",
    ),
    (
        "1_inflacion_lexica",
        "P3_adjetivo_vago",
        "es",
        r"\b(?:hol[ií]stic[oa]s?|sin[eé]rgic[oa]s?|multifac[eé]tic[oa]s?|"
        r"evidencia de manera inequ[ií]voca)\b|"
        r"\b(?:marco|enfoque|soluci[oó]n|ecosistema|estrategia)\s+"
        r"(?:integral|robust[oa])\b|"
        r"\bde\s+(?:manera|forma)\s+(?:integral|hol[ií]stica|robusta)\b",
    ),
    (
        "1_inflacion_lexica",
        "P3_adjetivo_vago_en",
        "en",
        r"\b(?:multifaceted|seamless(?:ly)?|underscor(?:e|es|ing)|overarching)\b",
    ),
    # Cat 2: Evitacion de copula y nominalizacion vacia
    (
        "2_evitacion_copula",
        "P4_copula_evitada",
        "es",
        r"\b(?:constituye un (?:elemento|factor|pilar|aspecto|mecanismo) "
        r"(?:clave|fundamental|central|esencial)|"
        r"se erige como|act[uú]a como (?:pilar|motor|catalizador|eje)|"
        r"representa un mecanismo fundamental|"
        r"funge como (?:eje|pilar|referente)|se posiciona como)\b",
    ),
    (
        "2_evitacion_copula",
        "P4_copula_evitada_en",
        "en",
        r"\b(?:serves as a (?:testament|cornerstone|pillar|catalyst|beacon)|"
        r"stands as a (?:cornerstone|testament|pillar)|"
        r"functions as a key)\b",
    ),
    (
        "2_evitacion_copula",
        "P5_nominalizacion_pesada",
        "es",
        r"\b(?:realizar una evaluaci[oó]n exhaustiva|"
        r"llevar a cabo la implementaci[oó]n|"
        r"efectuar un an[aá]lisis pormenorizado|se materializa como)\b",
    ),
    # Cat 3: Paralelismo negativo y falsos equilibrios
    (
        "3_paralelismo_negativo",
        "P7_antitesis_formulaica",
        "es",
        r"\bno se trata (?:meramente|solamente|[uú]nicamente) de [^.;]{2,90}, sino de\b|"
        r"\bm[aá]s all[aá] de ser [^.;]{2,70}, (?:constituye|representa|supone)\b|"
        r"\bno solo [^.;]{2,80}, sino tambi[eé]n\b",
    ),
    (
        "3_paralelismo_negativo",
        "P7_antitesis_formulaica_en",
        "en",
        r"\bnot merely (?:a|an|about) [^.;]{2,80}, but\b|"
        r"\bit(?:'s| is) not just [^.;]{2,80}, it(?:'s| is)\b|"
        r"\bnot only [^.;]{2,80}, but also\b",
    ),
    (
        "3_paralelismo_negativo",
        "P9_falso_equilibrio",
        "es",
        r"\bsi bien existen desaf[ií]os, las oportunidades\b|"
        r"\bpese a las limitaciones[^.;]{0,40}, el potencial\b",
    ),
    (
        "3_paralelismo_negativo",
        "P9_falso_equilibrio_en",
        "en",
        r"\bwhile challenges remain, (?:the )?opportunities\b|"
        r"\bdespite inherent limitations, (?:the )?potential\b",
    ),
    # Cat 4: Triadas mecanicas y gerundios de cierre superficiales
    (
        "4_triadas_y_gerundios",
        "P10_triada_mecanica",
        "es",
        r"\b(?:eficiente|transparente|sostenible|escalable|riguros[oa]|"
        r"sistem[aá]tic[oa]|exhaustiv[oa]|innovador[a]?|resiliente|flexible|"
        r"robust[oa]|integral|precis[oa]|din[aá]mic[oa]|estrat[eé]gic[oa]),\s+"
        r"(?:eficiente|transparente|sostenible|escalable|riguros[oa]|"
        r"sistem[aá]tic[oa]|exhaustiv[oa]|innovador[a]?|resiliente|flexible|"
        r"robust[oa]|integral|precis[oa]|din[aá]mic[oa]|estrat[eé]gic[oa])\s+y\s+"
        r"(?:eficiente|transparente|sostenible|escalable|riguros[oa]|"
        r"sistem[aá]tic[oa]|exhaustiv[oa]|innovador[a]?|resiliente|flexible|"
        r"robust[oa]|integral|precis[oa]|din[aá]mic[oa]|estrat[eé]gic[oa])\b",
    ),
    (
        "4_triadas_y_gerundios",
        "P10_triada_mecanica_en",
        "en",
        r"\b(?:efficient|transparent|sustainable|scalable|robust|"
        r"comprehensive|rigorous|seamless|innovative|resilient),\s+"
        r"(?:efficient|transparent|sustainable|scalable|robust|"
        r"comprehensive|rigorous|seamless|innovative|resilient),?\s+and\s+"
        r"(?:efficient|transparent|sustainable|scalable|robust|"
        r"comprehensive|rigorous|seamless|innovative|resilient)\b",
    ),
    (
        "4_triadas_y_gerundios",
        "P11_gerundio_cierre_vacio",
        "es",
        r",\s+(?:garantizando|asegurando|fomentando|consolidando|maximizando|"
        r"optimizando|potenciando|permitiendo|impulsando|facilitando)\s+"
        r"(?:as[ií]|de este modo|de esta manera|por ende)\b|"
        r",\s+(?:garantizando|asegurando|fomentando|consolidando|impulsando)\s+"
        r"(?:una|un|el|la|su)\s+(?:integraci[oó]n [oó]ptima|"
        r"adopci[oó]n|posici[oó]n|mejora continua)\b",
    ),
    (
        "4_triadas_y_gerundios",
        "P11_gerundio_cierre_vacio_en",
        "en",
        r",\s+(?:ensuring|fostering|enabling|highlighting|underscoring|"
        r"demonstrating)\s+(?:a\s+)?(?:seamless|optimal|comprehensive|"
        r"broader|lasting)\b",
    ),
    # Cat 6: Cierres ceremoniales y metadiscurso de chatbot
    (
        "6_cierres_y_metadiscurso",
        "P15_cierre_ceremonial",
        "es",
        r"\b(?:en s[ií]ntesis|en conclusi[oó]n|en definitiva),\s+"
        r"(?:lo anterior|el an[aá]lisis realizado|los hallazgos|todo ello)\s+"
        r"(?:demuestra|evidencia|confirma|pone de manifiesto)\b|"
        r"\ba continuaci[oó]n se (?:proceder[aá] a )?"
        r"(?:analizar[aá]|examinar[aá]|detallar[aá]|presentar[aá]|explorar[aá])\b",
    ),
    (
        "6_cierres_y_metadiscurso",
        "P15_cierre_ceremonial_en",
        "en",
        r"\bin summary,\s+(?:the aforementioned|these findings|this analysis)\s+"
        r"(?:demonstrates?|highlights?|underscores?)\b|"
        r"\bmoving forward\b|\blet(?:'s| us) delve into\b",
    ),
]

SYNONYM_CYCLE_ES_RE = re.compile(
    r"\b(?:el|la|dicho|dicha|este|esta|el citado|el mencionado|tal)\s+"
    r"(?:marco|andamiaje|planteamiento|constructo|sistema|modelo|"
    r"paradigma|enfoque|esquema|dispositivo|"
    r"propuesta|arquitectura|soluci[oó]n|herramienta|metodolog[ií]a)\b",
    re.IGNORECASE,
)

SYNONYM_CYCLE_EN_RE = re.compile(
    r"\b(?:the|this|said|such a)\s+"
    r"(?:framework|paradigm|approach|architecture|methodology|"
    r"system|solution|construct)\b",
    re.IGNORECASE,
)

CHATBOT_FILLER_RE = re.compile(
    r"(?:¡claro!|\baqu[ií] tienes\b|\bespero que (?:esto )?te (?:ayude|sirva)\b|"
    r"\bas an ai\b|\bcertainly!|\bhere is the\b|\blet me know if you\b)",
    re.IGNORECASE,
)

RAW_MARKDOWN_IN_PDF_TEX_RE = re.compile(
    r"(?:\*\*[^*\n]{1,60}\*\*|^\s*#{2,6}\s+\S|```)",
    re.MULTILINE,
)


def _blank_preserving_newlines(text: str) -> str:
    return re.sub(r"[^\n]", " ", text)


def _read_text(path: Path) -> tuple[str, str]:
    ext = path.suffix.lower()
    if ext == ".pdf":
        try:
            import pymupdf  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "Para auditar archivos .pdf es necesario tener instalado pymupdf."
            ) from exc
        doc = pymupdf.open(str(path))
        pages_text = [page.get_text("text") for page in doc]
        doc.close()
        return "\n".join(pages_text), "pdf"
    if ext == ".tex":
        return path.read_text(encoding="utf-8", errors="replace"), "tex"
    return path.read_text(encoding="utf-8", errors="replace"), "md"


def mask_protected_regions(text: str, fmt: str) -> str:
    """Enmascara regiones protegidas conservando exactamente los saltos de linea."""
    masked = text

    # 1. Seccion de Referencias / Bibliografia hasta siguiente seccion o EOF
    if fmt == "md":
        ref_pat = re.compile(
            r"(?im)^(#{1,6})\s*(?:\d+(?:\.\d+)*\.?\s*)?"
            r"(?:referencias(?:\s+bibliogr[aá]ficas|\s+oficiales)?|"
            r"bibliograf[ií]a|references|bibliography)\b[\s\S]*?(?=^#{1,2}\s+|\Z)"
        )
        masked = ref_pat.sub(lambda m: _blank_preserving_newlines(m.group(0)), masked)
    elif fmt == "tex":
        ref_pat = re.compile(
            r"(?is)\\(?:sub)*section\*?\{[^}]*"
            r"(?:referencias|bibliograf[ií]a|references|bibliography)"
            r"[^}]*\}[\s\S]*?(?=\\section\b|\\end\{document\}|\Z)"
        )
        masked = ref_pat.sub(lambda m: _blank_preserving_newlines(m.group(0)), masked)
    else:
        ref_pat = re.compile(
            r"(?im)^\s*(?:\d+(?:\.\d+)*\.?\s*)?"
            r"(?:referencias(?:\s+bibliogr[aá]ficas|\s+oficiales)?|"
            r"bibliograf[ií]a|references|bibliography)\b[\s\S]*?"
            r"(?=^\s*declaraci[oó]n\s+de\s+originalidad|\Z)"
        )
        masked = ref_pat.sub(lambda m: _blank_preserving_newlines(m.group(0)), masked)

    # 2. Bloques de codigo cercados y entornos LaTeX de codigo/tablas/ecuaciones
    for env in (
        r"```[\s\S]*?```",
        r"`[^`\n]+`",
        r"\\begin\{lstlisting\}[\s\S]*?\\end\{lstlisting\}",
        r"\\begin\{verbatim\}[\s\S]*?\\end\{verbatim\}",
        r"\\begin\{tabularx?\}[\s\S]*?\\end\{tabularx?\}",
        r"\\begin\{(?:equation|align|gather)\*?\}[\s\S]*?"
        r"\\end\{(?:equation|align|gather)\*?\}",
        r"\$\$[\s\S]*?\$\$",
        r"\\\[[\s\S]*?\\\]",
        r"\$[^$\n]+\$",
    ):
        masked = re.sub(
            env, lambda m: _blank_preserving_newlines(m.group(0)), masked
        )

    # 3. Tablas Markdown (lineas con |...|) y enunciados literales del profesor
    if fmt == "md":
        masked = re.sub(
            r"(?m)^\s*\|.*$",
            lambda m: _blank_preserving_newlines(m.group(0)),
            masked,
        )
        masked = re.sub(
            r"(?im)^\s*(?:>\s*)?\*\*enunciado[^*\n]*\*\*:?.*$",
            lambda m: _blank_preserving_newlines(m.group(0)),
            masked,
        )
    elif fmt == "tex":
        masked = re.sub(
            r"\\enunciado(?:\[[^\]]*\])?\{[\s\S]*?\}",
            lambda m: _blank_preserving_newlines(m.group(0)),
            masked,
        )

    # 4. URLs y citas literales entrecomilladas
    for pat in (
        r"\\url\{[^}]+\}",
        r"https?://\S+",
        r"«[^»\n]+»",
        r"“[^”\n]+”",
        r"``[^'\n]+''",
        r'"[^"\n]+"',
    ):
        masked = re.sub(
            pat, lambda m: _blank_preserving_newlines(m.group(0)), masked
        )

    return masked


def _strip_tex_commands_for_words(text: str) -> str:
    if "\\" not in text:
        return text
    cleaned = re.sub(r"(?m)^%.*$", " ", text)
    cleaned = re.sub(
        r"\\(?:documentclass|usepackage|geometry|setstretch|titleformat|"
        r"titlespacing|setlength|newcolumntype|IfFontExistsTF|setmainfont|"
        r"newunicodechar|pagestyle|AtBeginDocument|begin|end|vspace|noindent|"
        r"label|ref|cite|includegraphics|toprule|midrule|bottomrule)"
        r"(?:\[[^\]]*\])?(?:\{[^}]*\})*",
        " ",
        cleaned,
    )
    cleaned = re.sub(r"\\(?:textbf|textit|emph|section|subsection)\*?\{", " ", cleaned)
    cleaned = re.sub(r"[{}\\]", " ", cleaned)
    return cleaned


def _detect_language(text: str) -> str:
    es_hits = len(
        re.findall(
            r"\b(?:de|la|el|los|las|que|para|con|una|por|sobre|entre)\b",
            text,
            re.IGNORECASE,
        )
    )
    en_hits = len(
        re.findall(
            r"\b(?:the|of|and|to|in|for|with|that|this|from|between)\b",
            text,
            re.IGNORECASE,
        )
    )
    return "es" if es_hits >= en_hits else "en"


def _paragraph_spans(text: str) -> list[tuple[int, int, int, str]]:
    """Devuelve [(idx_1based, start_line, end_line, contenido)]."""
    lines = text.splitlines()
    paragraphs: list[tuple[int, int, int, str]] = []
    buf: list[str] = []
    start_line = 1
    p_idx = 0
    for lineno, line in enumerate(lines, start=1):
        if line.strip():
            if not buf:
                start_line = lineno
            buf.append(line)
        else:
            if buf:
                p_idx += 1
                paragraphs.append((p_idx, start_line, lineno - 1, "\n".join(buf)))
                buf = []
    if buf:
        p_idx += 1
        paragraphs.append((p_idx, start_line, len(lines), "\n".join(buf)))
    return paragraphs


def _normalize_paragraph_with_linemap(
    start_line: int, p_text: str
) -> tuple[str, list[int]]:
    """Une saltos suaves dentro del parrafo conservando el numero de linea de cada char."""
    norm_chars: list[str] = []
    line_map: list[int] = []
    cur_line = start_line
    for ch in p_text:
        if ch == "\n":
            norm_chars.append(" ")
            line_map.append(cur_line)
            cur_line += 1
        else:
            norm_chars.append(ch)
            line_map.append(cur_line)
    return "".join(norm_chars), line_map


def _split_sentences(prose: str) -> list[str]:
    safe = re.sub(
        r"\b(et al|e\.g|i\.e|p\. ej|Fig|Tab|Sec|núm|art|Dr|Prof)\.",
        r"\1<DOT>",
        prose,
    )
    safe = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", safe)
    parts = re.split(r"(?<=[.!?])\s+", safe)
    sentences = []
    for part in parts:
        words = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+", part.replace("<DOT>", "."))
        if len(words) >= 3:
            sentences.append(" ".join(words))
    return sentences


def analyze_document(
    input_path: Path,
    lang: str = "auto",
    max_density: float = 8.0,
    mode: str = "auto",
) -> dict[str, Any]:
    raw_text, fmt = _read_text(input_path)
    if mode == "auto":
        name_low = input_path.name.lower()
        if "apuntes" in name_low or "Super-Tabla" in raw_text or "Fórmula Madre" in raw_text:
            resolved_mode = "apuntes"
        elif (
            "sol." in name_low
            or "solucionados" in str(input_path).lower()
            or "\\ejercicio{" in raw_text
        ):
            resolved_mode = "ejercicios"
        else:
            resolved_mode = "proyecto"
    else:
        resolved_mode = mode
    masked_text = mask_protected_regions(raw_text, fmt)
    prose_text = _strip_tex_commands_for_words(masked_text) if fmt == "tex" else masked_text

    resolved_lang = _detect_language(prose_text) if lang == "auto" else lang
    paragraphs = _paragraph_spans(masked_text)

    # Conteo de palabras fuera de regiones protegidas
    words = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+", prose_text)
    word_count = len(words)

    incidents: list[dict[str, Any]] = []
    category_counts: Counter[str] = Counter()

    compiled_patterns = [
        (cat, pat_id, pat_lang, re.compile(regex_str, re.IGNORECASE))
        for cat, pat_id, pat_lang, regex_str in PATTERNS
        if lang == "auto" or pat_lang == lang
    ]
    cyc_regexes = (
        [("es", SYNONYM_CYCLE_ES_RE), ("en", SYNONYM_CYCLE_EN_RE)]
        if lang == "auto"
        else [("es", SYNONYM_CYCLE_ES_RE)]
        if lang == "es"
        else [("en", SYNONYM_CYCLE_EN_RE)]
    )

    for p_idx, s_line, _e_line, p_text in paragraphs:
        norm_p, line_map = _normalize_paragraph_with_linemap(s_line, p_text)
        if not norm_p.strip():
            continue

        # Categorias 1, 2, 3, 4 y 6
        for category, pattern_id, _pat_lang, regex in compiled_patterns:
            for match in regex.finditer(norm_p):
                pos = min(match.start(), max(0, len(line_map) - 1))
                lineno = line_map[pos] if line_map else s_line
                snippet = re.sub(r"\s+", " ", match.group(0)).strip()
                incidents.append(
                    {
                        "line": lineno,
                        "paragraph": p_idx,
                        "category": category,
                        "pattern": pattern_id,
                        "snippet": snippet[:120],
                    }
                )
                category_counts[category] += 1

        # Categoria 5: ciclado artificial de sinonimos por parrafo (>= 3 variantes distintas)
        for _cyc_lang, cyc_re in cyc_regexes:
            hits = [re.sub(r"\s+", " ", h).strip().lower() for h in cyc_re.findall(norm_p)]
            distinct_hits = sorted(set(hits))
            # Exige al menos 3 variantes distintas de sustantivo generico (distinta palabra nucleo)
            distinct_nouns = {h.split()[-1] for h in distinct_hits if h.split()}
            if len(distinct_hits) >= 3 and len(distinct_nouns) >= 3:
                incidents.append(
                    {
                        "line": s_line,
                        "paragraph": p_idx,
                        "category": "5_ciclado_sinonimos",
                        "pattern": "P13_rotacion_terminologica",
                        "snippet": " | ".join(distinct_hits[:4]),
                    }
                )
                category_counts["5_ciclado_sinonimos"] += 1
                break

    incidents.sort(key=lambda item: (item["line"], item["category"]))

    # Metricas estructurales y de PDF
    em_dash_count = len(re.findall(r"—|---", masked_text))
    em_dash_per_1k = round((em_dash_count / max(1, word_count)) * 1000.0, 2)

    if fmt == "md":
        all_bullets = re.findall(r"(?m)^\s*(?:[-*+]|\d+\.)\s+\S", masked_text)
        bold_colon_bullets = re.findall(
            r"(?m)^\s*(?:[-*+]|\d+\.)\s+\*\*[^*\n]+?(?::\*\*|\*\*\s*:)", masked_text
        )
    elif fmt == "tex":
        all_bullets = re.findall(r"(?m)^\s*\\item\b", masked_text)
        bold_colon_bullets = re.findall(
            r"(?m)^\s*\\item\s+\\textbf\{[^}\n]+?(?::\}|\}\s*:)", masked_text
        )
    else:
        all_bullets = re.findall(r"(?m)^\s*(?:[•\-\*▪■]|\d+\.)\s+\S", masked_text)
        bold_colon_bullets = re.findall(
            r"(?m)^\s*(?:[•\-\*▪■]|\d+\.)\s+[A-ZÁÉÍÓÚÑ][^:\n]{2,65}:", masked_text
        )

    bullet_count = len(all_bullets)
    bold_colon_count = len(bold_colon_bullets)
    bold_colon_pct = (
        round((bold_colon_count / bullet_count) * 100.0, 2)
        if bullet_count > 0
        else 0.0
    )

    # Burstiness sintactica (media y desviacion tipica de longitud de oraciones)
    prose_paragraphs = []
    for _idx, _sl, _el, p_text in paragraphs:
        stripped = p_text.strip()
        if not stripped:
            continue
        if stripped.startswith("#") or stripped.startswith("-") or stripped.startswith("*"):
            continue
        clean_p = _strip_tex_commands_for_words(stripped) if fmt == "tex" else stripped
        clean_p = re.sub(r"\s+", " ", clean_p).strip()
        if len(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+", clean_p)) >= 12:
            prose_paragraphs.append(clean_p)

    sent_lengths: list[int] = []
    for p_text in prose_paragraphs:
        for sent in _split_sentences(p_text):
            sent_lengths.append(len(sent.split()))

    if sent_lengths:
        mean_len = sum(sent_lengths) / len(sent_lengths)
        variance = sum((x - mean_len) ** 2 for x in sent_lengths) / len(sent_lengths)
        std_len = math.sqrt(variance)
    else:
        mean_len = 0.0
        std_len = 0.0

    # Porcentaje de inicios de parrafo repetitivos (primeras 2 palabras)
    openers: list[str] = []
    for p_text in prose_paragraphs:
        p_words = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", p_text.lower())
        if len(p_words) >= 2:
            openers.append(f"{p_words[0]} {p_words[1]}")
    opener_counts = Counter(openers)
    repeated_paragraphs = sum(1 for op in openers if opener_counts[op] > 1)
    repeated_starts_pct = (
        round((repeated_paragraphs / len(openers)) * 100.0, 2)
        if openers
        else 0.0
    )

    # Detector de restos de chatbot / Markdown crudo
    chatbot_hits = [
        re.sub(r"\s+", " ", m.group(0)).strip()
        for m in CHATBOT_FILLER_RE.finditer(masked_text)
    ]
    raw_md_hits: list[str] = []
    if fmt in ("pdf", "tex"):
        raw_md_hits = [
            re.sub(r"\s+", " ", m.group(0)).strip()
            for m in RAW_MARKDOWN_IN_PDF_TEX_RE.finditer(masked_text)
        ]

    tic_count = len(incidents)
    density_per_1k = round((tic_count / max(1, word_count)) * 1000.0, 2)
    needs_polish = density_per_1k > max_density or len(chatbot_hits) > 0 or len(raw_md_hits) > 0

    return {
        "file": str(input_path),
        "format": fmt,
        "mode": resolved_mode,
        "language": resolved_lang,
        "word_count_analyzed": word_count,
        "tic_count": tic_count,
        "density_per_1k_words": density_per_1k,
        "max_density_threshold": max_density,
        "needs_surgical_polish": needs_polish,
        "category_counts": dict(sorted(category_counts.items())),
        "structural_metrics": {
            "em_dash_count": em_dash_count,
            "em_dash_per_1k_words": em_dash_per_1k,
            "total_bullets": bullet_count,
            "bold_colon_bullets": bold_colon_count,
            "bold_colon_pct": bold_colon_pct,
            "sentence_count": len(sent_lengths),
            "sentence_length_mean": round(mean_len, 2),
            "sentence_length_std": round(std_len, 2),
            "repeated_paragraph_starts_pct": repeated_starts_pct,
        },
        "remnants": {
            "chatbot_fillers": chatbot_hits,
            "raw_markdown_leaks": raw_md_hits,
        },
        "incidents": incidents,
    }


def _extract_invariance_tokens(text: str) -> dict[str, Counter[str]]:
    # 1. Numeros, decimales, porcentajes y anios (sin capturar digitos pegados a letras p99)
    raw_nums = re.findall(r"(?<![A-Za-z_])\d+(?:[.,]\d+)*\s*%?", text)
    nums = Counter(re.sub(r"\s+", "", n) for n in raw_nums)

    # 2. Bloques matematicos ($$...$$, \[...\], $...$)
    math_blocks: list[str] = []
    temp = text
    for pat in (r"\$\$[\s\S]*?\$\$", r"\\\[[\s\S]*?\\\]", r"\$[^$\n]+\$"):
        for m in re.finditer(pat, temp):
            math_blocks.append(re.sub(r"\s+", " ", m.group(0)).strip())
        temp = re.sub(pat, " ", temp)
    maths = Counter(math_blocks)

    # 3. Citas academicas (Autor, 2023) y [n]
    parenthetical = re.findall(
        r"\([A-ZÁÉÍÓÚÑ][^()\n]{1,120}?\b(?:19|20)\d{2}[a-z]?\)", text
    )
    bracketed = re.findall(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", text)
    cites = Counter(
        [re.sub(r"\s+", " ", c).strip() for c in parenthetical + bracketed]
    )

    # 4. Referencias cruzadas ruta#seccion
    anchors = Counter(
        re.findall(r"[A-Za-z0-9_.\-/]+#[A-Za-z0-9_.\-]+", text)
    )

    return {
        "numbers": nums,
        "math_blocks": maths,
        "citations": cites,
        "anchors": anchors,
    }


def verify_invariance(before_path: Path, after_path: Path) -> tuple[bool, dict[str, Any]]:
    before_text, _ = _read_text(before_path)
    after_text, _ = _read_text(after_path)

    before_toks = _extract_invariance_tokens(before_text)
    after_toks = _extract_invariance_tokens(after_text)

    diffs: dict[str, dict[str, dict[str, int]]] = {}
    ok = True
    for key in ("numbers", "math_blocks", "citations", "anchors"):
        missing = dict(before_toks[key] - after_toks[key])
        added = dict(after_toks[key] - before_toks[key])
        if missing or added:
            ok = False
            diffs[key] = {"missing": missing, "added": added}

    report = {
        "status": "INVARIANCE_OK" if ok else "INVARIANCE_FAILED",
        "before_file": str(before_path),
        "after_file": str(after_path),
        "counts_before": {k: sum(v.values()) for k, v in before_toks.items()},
        "counts_after": {k: sum(v.values()) for k, v in after_toks.items()},
        "diffs": diffs,
    }
    return ok, report


def _print_report(report: dict[str, Any]) -> None:
    print(
        f"Archivo: {report['file']} ({report['format']}, "
        f"modo={report.get('mode', 'proyecto')}, idioma={report['language']})"
    )
    print(
        f"Palabras analizadas: {report['word_count_analyzed']} | "
        f"Tics: {report['tic_count']} | "
        f"Densidad: {report['density_per_1k_words']} / 1.000 palabras "
        f"(umbral={report['max_density_threshold']})"
    )
    sm = report["structural_metrics"]
    print(
        f"Estructural: rayas={sm['em_dash_count']} ({sm['em_dash_per_1k_words']}/1k) | "
        f"bold-colon={sm['bold_colon_bullets']}/{sm['total_bullets']} ({sm['bold_colon_pct']}%) | "
        f"oracion media={sm['sentence_length_mean']} sd={sm['sentence_length_std']} | "
        f"inicios repetidos={sm['repeated_paragraph_starts_pct']}%"
    )
    rem = report["remnants"]
    if rem["chatbot_fillers"] or rem["raw_markdown_leaks"]:
        print(
            f"Restos detectados -> chatbot={rem['chatbot_fillers']} | "
            f"markdown_crudo={rem['raw_markdown_leaks']}"
        )
    if report["incidents"]:
        print("\nLinea | Parrafo | Categoria | Patron | Fragmento")
        print("-" * 72)
        for inc in report["incidents"]:
            print(
                f"{inc['line']} | P{inc['paragraph']} | {inc['category']} | "
                f"{inc['pattern']} | {inc['snippet']}"
            )
    else:
        print("Sin incidencias de estilo detectadas en texto analizable.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Auditor determinista Humanizer Academico (0 tokens LLM)."
    )
    parser.add_argument("--input", type=Path, help="Archivo .md, .tex o .pdf a auditar.")
    parser.add_argument(
        "--lang",
        choices=["es", "en", "auto"],
        default="auto",
        help="Idioma del texto (default: auto).",
    )
    parser.add_argument(
        "--mode",
        choices=["proyecto", "ejercicios", "apuntes", "auto"],
        default="auto",
        help="Modo de documento: proyecto, ejercicios, apuntes o auto (default: auto).",
    )
    parser.add_argument("--json-report", type=Path, help="Ruta para guardar reporte JSON.")
    parser.add_argument(
        "--max-density",
        type=float,
        default=8.0,
        help="Umbral de densidad de tics por 1.000 palabras (default: 8.0).",
    )
    parser.add_argument(
        "--verify-invariance",
        nargs=2,
        metavar=("ANTES", "DESPUES"),
        type=Path,
        help="Verifica conservacion exacta de cifras, formulas, citas y anclas.",
    )

    args = parser.parse_args()

    if args.verify_invariance:
        ok, inv_report = verify_invariance(
            args.verify_invariance[0], args.verify_invariance[1]
        )
        if args.json_report:
            args.json_report.parent.mkdir(parents=True, exist_ok=True)
            args.json_report.write_text(
                json.dumps(inv_report, indent=2, ensure_ascii=False), encoding="utf-8"
            )
        print(json.dumps(inv_report, indent=2, ensure_ascii=False))
        return 0 if ok else 2

    if not args.input:
        parser.error("Debe especificar --input o --verify-invariance.")

    if not args.input.exists():
        print(f"ERROR: No existe el archivo {args.input}", file=sys.stderr)
        return 1

    report = analyze_document(
        args.input, lang=args.lang, max_density=args.max_density, mode=args.mode
    )
    _print_report(report)
    if args.json_report:
        args.json_report.parent.mkdir(parents=True, exist_ok=True)
        args.json_report.write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

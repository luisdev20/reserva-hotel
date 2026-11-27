#!/usr/bin/env python3
"""Genera el manual HTML e imprime el PDF con Edge.

Uso: python3 manual/build_manual.py
"""
from __future__ import annotations

import html
import re
import subprocess
from pathlib import Path

import fitz  # PyMuPDF

MANUAL_DIR = Path(__file__).resolve().parent
ROOT = MANUAL_DIR.parent
HTML_OUT = MANUAL_DIR / "manual.html"
PDF_OUT = MANUAL_DIR / "Manual_Exposicion_AndesSuites.pdf"
EDGE = Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")

CODE_RE = re.compile(r"@@CODE\|([^|]+)\|(\d+)\|(\d+)\|([0-9,]*)@@")

LANG_BY_SUFFIX = {
    ".java": ("java", "JAVA"),
    ".ts": ("ts", "TS"),
    ".properties": ("conf", "PROPS"),
    ".yml": ("conf", "YAML"),
    ".yaml": ("conf", "YAML"),
    ".sql": ("sql", "SQL"),
}


def short_path(path: str) -> str:
    if path.startswith("src/main/java/sistemaReserva/"):
        return ".../" + path[len("src/main/java/sistemaReserva/"):]
    if path.startswith("frontend/src/app/"):
        return "frontend/.../" + path[len("frontend/src/app/"):]
    return path


def render_code(match: re.Match[str]) -> str:
    path, start_s, end_s, highlights_s = match.groups()
    start, end = int(start_s), int(end_s)
    highlights = {int(x) for x in highlights_s.split(",") if x.strip()}

    source = (ROOT / path).read_text(encoding="utf-8").splitlines()
    if end > len(source):
        raise SystemExit(f"Rango inválido: {path} solo tiene {len(source)} líneas (pediste {end}).")

    lang, badge = LANG_BY_SUFFIX.get(Path(path).suffix, ("java", "CODE"))

    rows: list[str] = []
    for number in range(start, end + 1):
        text = html.escape(source[number - 1], quote=False)
        css = "cl hl" if number in highlights else "cl"
        rows.append(
            f'<div class="{css}"><span class="ln">{number}</span>'
            f'<span class="lc">{text}</span></div>'
        )

    return (
        '<div class="code-wrap">'
        f'<div class="code-head"><span class="path" title="{html.escape(path)}">'
        f"{html.escape(short_path(path))} · líneas {start}–{end}</span>"
        f'<span class="badge">{badge}</span></div>'
        f'<div class="code" data-lang="{lang}">' + "".join(rows) + "</div></div>"
    )


def build_html() -> str:
    head = (MANUAL_DIR / "head.html").read_text(encoding="utf-8")
    body = "".join(
        (MANUAL_DIR / f"part{i}.html").read_text(encoding="utf-8")
        for i in range(1, 5)
    )
    script = (MANUAL_DIR / "script.js").read_text(encoding="utf-8")
    document = head + body + f"\n<script>\n{script}\n</script>\n</body>\n</html>\n"
    document = CODE_RE.sub(render_code, document)
    HTML_OUT.write_text(document, encoding="utf-8")
    return document


def print_pdf() -> None:
    if PDF_OUT.exists():
        PDF_OUT.unlink()
    cmd = [
        str(EDGE),
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--virtual-time-budget=5000",
        f"--print-to-pdf={PDF_OUT}",
        HTML_OUT.as_uri(),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if not PDF_OUT.exists():
        print(result.stdout)
        print(result.stderr)
        raise SystemExit("Edge no generó el PDF.")


def stamp_pdf() -> None:
    doc = fitz.open(PDF_OUT)
    page_count = doc.page_count

    for index, page in enumerate(doc):
        if index == 0:
            continue
        # Las portadillas de parte tienen fondo oscuro y su propio pie.
        probe = page.get_pixmap(clip=fitz.Rect(0, 0, 30, 30), colorspace=fitz.csRGB)
        r, g, b = probe.pixel(10, 10)
        if (r + g + b) / 3 < 90:
            continue
        width, height = page.rect.width, page.rect.height
        y = height - 18
        page.draw_line(
            fitz.Point(42, height - 30),
            fitz.Point(width - 42, height - 30),
            color=(0.86, 0.83, 0.76),
            width=0.5,
        )
        page.insert_text(
            (42, y),
            "Andes Suites · Manual de exposición",
            fontsize=6.5,
            fontname="helv",
            color=(0.46, 0.51, 0.49),
        )
        page.insert_text(
            (width - 82, y),
            f"{index + 1} / {page_count}",
            fontsize=6.5,
            fontname="helv",
            color=(0.46, 0.51, 0.49),
        )

    toc_spec = [
        ("Portada", "Un sistema de reservas"),
        ("Cómo usar y reparto", "Tres voces, una sola historia"),
        ("El sistema en una página", "Qué se puede demostrar"),
        ("Mapa del código", "Dónde está cada cosa"),
        ("Arquitectura y flujo", "Una petición, cuatro capas"),
        ("Bloque datos · PostgreSQL y JPA", "Los datos y el modelo"),
        ("PostgreSQL: conexión y esquema", "PostgreSQL real, no una base de juguete"),
        ("Modelo relacional y JPA", "Cuatro tablas, tres relaciones"),
        ("pgAdmin: tablas reales", "Tablas reales, restricciones reales"),
        ("Repositorios y JPQL", "El puente entre Java y SQL"),
        ("Bloque API · REST y Angular", "La API y la puerta"),
        ("Spring Boot y CRUD", "El CRUD, pero con reglas"),
        ("DTOs y validación", "Validar antes de guardar"),
        ("Manejo de errores", "Un solo formato de error"),
        ("REST: contrato", "Recursos, verbos y códigos"),
        ("REST en acción", "Un login y una reserva por HTTP"),
        ("JWT y roles", "Un token, dos roles, cero sesiones"),
        ("Filtro JWT", "Del encabezado al SecurityContext"),
        ("Angular: rutas y guards", "Rutas con carga diferida y guards"),
        ("Angular: servicios y datos", "Un interceptor pone el token"),
        ("Angular: formularios", "Validar en el navegador, revalidar"),
        ("Bloque lógica · Reservas", "Dos personas, la misma suite"),
        ("Flujo de reserva", "Una reserva, seis decisiones"),
        ("Solapamiento", "Si la salida es el día 6"),
        ("Total y cancelación", "El total se calcula en el servidor"),
        ("Concurrencia y lock", "Dos clics a la vez, una sola reserva"),
        ("Angular: wizard", "El calendario bloquea; el backend decide"),
        ("Preguntas · Datos", "PREGUNTAS · BLOQUE DATOS · CRUZ"),
        ("Preguntas · API", "PREGUNTAS · BLOQUE API · SEBASTIÁN"),
        ("Preguntas · Lógica", "PREGUNTAS · BLOQUE LÓGICA · LUIS"),
        ("Preguntas cruzadas", "Las que puede responder cualquiera"),
        ("Reparto y demo", "Quién dice qué y en qué orden"),
        ("Checklist final", "Checklist de 10 minutos"),
    ]

    normalized = [re.sub(r"\s+", " ", page.get_text()) for page in doc]
    toc: list[list] = []
    for title, needle in toc_spec:
        for index, text in enumerate(normalized):
            if needle in text:
                toc.append([1, title, index + 1])
                break
    if toc:
        doc.set_toc(toc)

    doc.set_metadata(
        {
            "title": "Manual de exposición — Andes Suites",
            "author": "Luis Escobedo, Cruz, Sebastián",
            "subject": "Spring Boot, PostgreSQL, JPA, REST y Angular",
            "keywords": "reservas, Spring Boot, PostgreSQL, JPA, REST, Angular, JWT",
            "creator": "Manual generado para la exposición de Andes Suites",
        }
    )
    doc.saveIncr()
    doc.close()


def previews() -> None:
    import math
    import os

    doc = fitz.open(PDF_OUT)
    if os.environ.get("ANDES_PREVIEWS") == "1":
        from PIL import Image

        for index in range(doc.page_count):
            pix = doc[index].get_pixmap(dpi=70)
            pix.save(MANUAL_DIR / f"preview-{index + 1:02d}.png")

        thumbs = []
        for page in doc:
            pix = page.get_pixmap(dpi=58)
            thumbs.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))

        if thumbs:
            cols = 5
            rows = math.ceil(len(thumbs) / cols)
            width, height = thumbs[0].size
            sheet = Image.new("RGB", (cols * width, rows * height), "#d9d4ca")
            for index, thumb in enumerate(thumbs):
                x = (index % cols) * width
                y = (index // cols) * height
                sheet.paste(thumb, (x, y))
            sheet.save(MANUAL_DIR / "contact-sheet.png")

    print(f"PDF: {PDF_OUT} ({doc.page_count} páginas)")
    doc.close()


if __name__ == "__main__":
    build_html()
    print_pdf()
    stamp_pdf()
    previews()

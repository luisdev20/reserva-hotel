#!/usr/bin/env python3
"""Genera la presentación breve de la exposición (PPTX + PDF)."""
from __future__ import annotations

import subprocess
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
PPTX = HERE / "Presentacion_Logica_Negocio.pptx"

W, H = 13.333, 7.5
INK = RGBColor(0x17, 0x34, 0x3A)
DARK = RGBColor(0x0F, 0x2A, 0x30)
TEAL = RGBColor(0x0B, 0x4F, 0x5C)
GOLD = RGBColor(0xC4, 0x9A, 0x4A)
CREAM = RGBColor(0xFB, 0xF7, 0xEE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY = RGBColor(0x61, 0x73, 0x6F)
LIGHT = RGBColor(0xE4, 0xDD, 0xCE)
RED = RGBColor(0x9D, 0x3E, 0x37)
GREEN = RGBColor(0x2F, 0x6B, 0x4F)
PALE_TEAL = RGBColor(0xEE, 0xF6, 0xF3)
PALE_GOLD = RGBColor(0xF7, 0xF2, 0xE7)
PALE_RED = RGBColor(0xF6, 0xDE, 0xDB)
DARK_LINE = RGBColor(0x2D, 0x6A, 0x72)

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def fmt_run(run, size=12, color=INK, bold=False, font="Arial", italic=False):
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.name = font
    run.font.italic = italic


def text(slide, value, x, y, w, h, size=12, color=INK, bold=False,
         font="Arial", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    r = p.add_run()
    r.text = value
    fmt_run(r, size, color, bold, font)
    return box


def rich(slide, x, y, w, h, paragraphs, size=11, color=INK, font="Arial",
         spacing=1.05, anchor=MSO_ANCHOR.TOP):
    """paragraphs: list of list of dicts {text,size,color,bold,font}."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, runs in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = spacing
        for spec in runs:
            r = p.add_run()
            r.text = spec.get("text", "")
            fmt_run(r, spec.get("size", size), spec.get("color", color),
                    spec.get("bold", False), spec.get("font", font),
                    spec.get("italic", False))
    return box


def card(slide, x, y, w, h, fill=WHITE, line=LIGHT, radius=0.08, line_width=0.8):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.adjustments[0] = radius
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line
    shape.line.width = Pt(line_width)
    shape.shadow.inherit = False
    return shape


def circle(slide, x, y, d, fill=TEAL, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    return shape


def line(slide, x1, y1, x2, y2, color=LIGHT, width=1.0):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    return conn


def bg(slide, color=CREAM):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def header(slide, kicker, title, subtitle=None):
    text(slide, kicker.upper(), 0.65, 0.42, 11.8, 0.25, 9, GOLD, True, "Arial")
    text(slide, title, 0.65, 0.67, 12.0, 0.85, 25, INK, False, "Georgia")
    if subtitle:
        text(slide, subtitle, 0.65, 1.42, 11.9, 0.45, 10.5, GRAY, False, "Arial")


def footer(slide, n, dark=False):
    color = RGBColor(0x8A, 0x97, 0x93) if not dark else RGBColor(0x7F, 0x95, 0x90)
    line(slide, 0.65, 7.02, 12.68, 7.02, RGBColor(0xD8, 0xD1, 0xC2) if not dark else RGBColor(0x2A, 0x48, 0x4D), 0.6)
    text(slide, "Andes Suites · Exposición", 0.65, 7.10, 6.0, 0.22, 7, color)
    text(slide, f"{n} / 8", 11.95, 7.10, 0.75, 0.22, 7, color, align=PP_ALIGN.RIGHT)


def chip(slide, x, y, w, h, label, value, fill=WHITE, line=LIGHT, label_color=GRAY,
         value_color=INK, value_size=13, label_size=7.5):
    card(slide, x, y, w, h, fill, line)
    text(slide, label.upper(), x + 0.14, y + 0.10, w - 0.28, 0.18, label_size, label_color, True)
    text(slide, value, x + 0.14, y + 0.28, w - 0.28, h - 0.34, value_size, value_color, True, "Georgia")


def code_ref(slide, x, y, w, path, lines, note=None, size=8.2):
    paras = [[
        {"text": path, "size": size, "color": INK, "font": "Menlo"},
        {"text": f"  ·  {lines}", "size": size, "color": GOLD, "font": "Menlo", "bold": True},
    ]]
    if note:
        paras.append([{"text": note, "size": 8.2, "color": GRAY, "font": "Arial"}])
    return rich(slide, x, y, w, 0.5, paras, size=size, spacing=1.02)


def simple_table(slide, x, y, w, h, rows, widths=None):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shape.table
    tbl.first_row = True
    tbl.horz_banding = False
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(h / len(rows))
        for j, value in enumerate(row):
            cell = tbl.cell(i, j)
            cell.text_frame.clear()
            cell.margin_left = Inches(0.05)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = value
            fmt_run(r, 7.4, WHITE if i == 0 else INK, i == 0, "Arial")
            cell.fill.solid()
            cell.fill.fore_color.rgb = TEAL if i == 0 else (WHITE if i % 2 else RGBColor(0xFA, 0xF7, 0xF0))
    if widths:
        for j, width in enumerate(widths):
            tbl.columns[j].width = Inches(width)
    return tbl


# ============================================================
# 1. PORTADA
# ============================================================
s = prs.slides.add_slide(BLANK)
bg(s, DARK)
text(s, "▲", 0.65, 0.50, 0.45, 0.45, 18, GOLD, True, "Arial")
text(s, "ANDES SUITES · EXPOSICIÓN", 1.15, 0.55, 7.0, 0.3, 9, GOLD, True)
text(s, "10", 10.0, 0.25, 3.0, 2.8, 190, RGBColor(0x1A, 0x3E, 0x45), True, "Georgia", PP_ALIGN.RIGHT)
text(s, "Lógica de negocio\nen 10 minutos", 0.65, 2.05, 9.4, 1.8, 35, RGBColor(0xF7, 0xF2, 0xE7), False, "Georgia", spacing=0.95)
text(s, "2 min de reglas  +  8 min de código", 0.68, 4.02, 7.0, 0.35, 13, GOLD, True)
text(s, "El código se muestra en VSCode. Estas diapositivas son solo el mapa.", 0.68, 4.45, 8.4, 0.4, 10.5, RGBColor(0xB9, 0xCB, 0xC7))
chip(s, 0.68, 5.30, 3.75, 0.95, "Turno 1", "Sebastián · 3 min", RGBColor(0x14, 0x3F, 0x47), DARK_LINE, GRAY, RGBColor(0xF3, 0xEA, 0xD8), 12)
chip(s, 4.62, 5.30, 3.75, 0.95, "Turno 2", "Cruz · 3 min", RGBColor(0x14, 0x3F, 0x47), DARK_LINE, GRAY, RGBColor(0xF3, 0xEA, 0xD8), 12)
chip(s, 8.56, 5.30, 3.75, 0.95, "Turno 3 · cierre", "Luis · 4 min", RGBColor(0x14, 0x3F, 0x47), DARK_LINE, GRAY, RGBColor(0xF3, 0xEA, 0xD8), 12)
text(s, "Diciembre 2026", 0.68, 6.72, 4.0, 0.25, 8, RGBColor(0x7F, 0x95, 0x90))

# ============================================================
# 2. REGLAS DE NEGOCIO
# ============================================================
s = prs.slides.add_slide(BLANK)
bg(s, CREAM)
header(s, "Bloque 1 · Sebastián · 2 minutos", "Qué debe cumplir una reserva",
       "Antes de abrir VSCode, estas son las reglas que el código protege.")

rules = [
    ("01", "Fechas válidas", "Entrada hoy o futuro; salida posterior a la entrada."),
    ("02", "Sin sobreventa", "Una suite no puede tener dos reservas activas cruzadas."),
    ("03", "Check-out exclusivo", "El día de salida la suite vuelve a estar libre."),
    ("04", "Total en servidor", "noches × precio; Angular no envía el total."),
    ("05", "Cancelación", "Solo antes del check-in, una vez, dueño o admin."),
    ("06", "Historial", "Cancelar cambia el estado; no se borra la reserva."),
]
positions = [(0.65, 1.95), (6.75, 1.95), (0.65, 3.18), (6.75, 3.18), (0.65, 4.41), (6.75, 4.41)]
for (num, title, desc), (x, y) in zip(rules, positions):
    card(s, x, y, 5.90, 1.02)
    circle(s, x + 0.16, y + 0.18, 0.42, TEAL)
    text(s, num, x + 0.16, y + 0.27, 0.42, 0.18, 7, WHITE, True, align=PP_ALIGN.CENTER)
    text(s, title, x + 0.75, y + 0.14, 4.8, 0.3, 13, INK, True, "Georgia")
    text(s, desc, x + 0.75, y + 0.46, 4.9, 0.45, 9.2, GRAY)
text(s, "Estas reglas se ven en:  ReservaService  ·  ReservaRepository  ·  Reserva", 0.65, 5.75, 11.9, 0.35, 9.5, TEAL, True)
card(s, 0.65, 6.18, 12.0, 0.55, PALE_TEAL, RGBColor(0xCF, 0xE4, 0xDD))
text(s, "La base de datos también las refuerza con CHECK, FK y UNIQUE.", 0.85, 6.34, 11.5, 0.25, 9, TEAL)
footer(s, 2)

# ============================================================
# 3. MAPA DE CÓDIGO
# ============================================================
s = prs.slides.add_slide(BLANK)
bg(s, CREAM)
header(s, "Guion · 10 minutos", "Qué abre cada uno en VSCode",
       "No se leen las diapositivas: se usan como índice para ir al archivo y a la línea.")

people = [
    ("SEBASTIÁN", "3 min", "2 lógica + 1 código", GOLD,
     [("controller/ServicioController.java", "26–45"),
      ("service/ServicioService.java", "106–131"),
      ("dto/ServicioDTO.java", "15–37"),
      ("security/SecurityConfig.java", "52–86")],
     "Un endpoint de punta a punta, validación y roles."),
    ("CRUZ", "3 min", "código", TEAL,
     [("model/Reserva.java", "9–48"),
      ("repository/ReservaRepository.java", "22–48"),
      ("repository/ServicioRepository.java", "30–34, 44–60"),
      ("resources/application.properties", "12–31")],
     "Modelo JPA, JPQL, constraints e índices."),
    ("LUIS", "4 min", "código + cierre", RED,
     [("service/ReservaService.java", "35–75, 80–99, 119–144"),
      ("repository/ReservaRepository.java", "35–48"),
      ("repository/ServicioRepository.java", "30–34"),
      ("model/Reserva.java", "10–14")],
     "Crear sin sobreventa, lock, total y cancelación."),
]
y = 1.78
for name, time, detail, color, files, purpose in people:
    card(s, 0.65, y, 12.0, 1.52)
    card(s, 0.65, y, 0.08, 1.52, color, color)
    text(s, name, 0.95, y + 0.16, 2.2, 0.32, 15, INK, True, "Georgia")
    text(s, f"{time}  ·  {detail}", 0.95, y + 0.53, 2.3, 0.25, 8.2, color, True)
    text(s, purpose, 0.95, y + 0.90, 2.35, 0.45, 8.2, GRAY)
    for j, (path, lines) in enumerate(files):
        code_ref(s, 3.45, y + 0.14 + j * 0.31, 8.7, path, lines, size=8.0)
    y += 1.65
text(s, "Orden: Sebastián (lógica)  →  Cruz (datos)  →  Luis (regla crítica).", 0.65, 6.70, 11.9, 0.25, 9, GRAY, True)
footer(s, 3)

# ============================================================
# 4. SEBASTIÁN
# ============================================================
s = prs.slides.add_slide(BLANK)
bg(s, CREAM)
header(s, "Turno 1 · Sebastián · 3 minutos", "De la regla al endpoint",
       "2 minutos de lógica + 1 minuto de código: un recurso de punta a punta.")

steps = [
    ("1", "HTTP", "ServicioController", "26–45", "GET y POST; ResponseEntity y códigos."),
    ("2", "Negocio", "ServicioService", "106–131", "Valida duplicado, categoría y guarda."),
    ("3", "Contrato", "ServicioDTO", "15–37", "@NotBlank, @Positive, @Min, @Max."),
    ("4", "Seguridad", "SecurityConfig", "52–86", "POST/PUT/DELETE solo ADMIN; JWT."),
]
y = 1.82
for num, label, path, lines, desc in steps:
    card(s, 0.65, y, 6.15, 0.98)
    circle(s, 0.82, y + 0.18, 0.40, GOLD)
    text(s, num, 0.82, y + 0.27, 0.40, 0.16, 7, DARK, True, align=PP_ALIGN.CENTER)
    text(s, label.upper(), 1.38, y + 0.12, 1.1, 0.2, 7, GRAY, True)
    code_ref(s, 2.42, y + 0.08, 4.2, path, lines, size=7.9)
    text(s, desc, 1.38, y + 0.40, 5.1, 0.42, 8.6, GRAY)
    y += 1.10

card(s, 7.15, 1.82, 5.55, 2.55, PALE_GOLD, RGBColor(0xEA, 0xDF, 0xCA))
text(s, "Qué decir", 7.40, 1.98, 2.0, 0.25, 8, GOLD, True)
text(s, "“El controlador no sabe SQL;\nel servicio decide;\nel DTO valida.”", 7.40, 2.28, 4.9, 1.2, 15, INK, False, "Georgia", spacing=1.1)
text(s, "Si el frontend se salta la validación, el backend responde 400.", 7.40, 3.62, 4.9, 0.5, 9, GRAY)
card(s, 7.15, 4.62, 5.55, 1.55, PALE_TEAL, RGBColor(0xCF, 0xE4, 0xDD))
text(s, "Abrir en VSCode", 7.40, 4.78, 2.5, 0.25, 8, TEAL, True)
text(s, "Controller  →  Service  →  DTO\nmostrar el flujo, no leer todo.", 7.40, 5.08, 4.9, 0.8, 10.5, TEAL, False, "Georgia", spacing=1.05)
text(s, "La lógica de reservas se protege en ReservaService; aquí se ve cómo la API expone un recurso.", 0.65, 6.45, 12.0, 0.3, 8.5, GRAY)
footer(s, 4)

# ============================================================
# 5. CRUZ
# ============================================================
s = prs.slides.add_slide(BLANK)
bg(s, CREAM)
header(s, "Turno 2 · Cruz · 3 minutos", "Dónde viven los datos",
       "Cuatro tablas, tres relaciones y las restricciones que sobreviven al código.")

boxes = [
    ("USUARIOS", "id · email UQ · rol", 0.75, 1.85, PALE_TEAL, TEAL),
    ("SERVICIOS", "id · nombre UQ · precio · categoria_id", 3.85, 1.85, PALE_GOLD, GOLD),
    ("CATEGORIAS", "id · nombre UQ", 0.75, 3.78, PALE_GOLD, GOLD),
    ("RESERVAS", "id · fechas · total · usuario_id · servicio_id", 3.85, 3.78, PALE_RED, RED),
]
for title, fields, x, y, fill, color in boxes:
    card(s, x, y, 2.55, 1.18, fill, color)
    text(s, title, x + 0.14, y + 0.12, 2.2, 0.25, 10, color, True, "Georgia")
    text(s, fields, x + 0.14, y + 0.43, 2.25, 0.7, 7.6, INK)
text(s, "1 usuario → N reservas", 0.80, 3.08, 2.4, 0.2, 7.2, TEAL, True)
text(s, "1 categoría → N servicios", 3.90, 3.08, 2.5, 0.2, 7.2, GOLD, True)
text(s, "1 servicio → N reservas", 3.90, 3.30, 2.5, 0.2, 7.2, GOLD, True)
text(s, "clasifica el catálogo", 0.80, 5.02, 2.4, 0.2, 7.2, GOLD, True)
text(s, "une usuario + servicio", 3.90, 5.08, 2.5, 0.2, 7.2, RED, True)

card(s, 6.80, 1.85, 5.85, 4.55)
text(s, "Archivos clave", 7.05, 2.00, 2.5, 0.25, 8, TEAL, True)
refs = [
    ("model/Reserva.java", "9–48", "@Entity, @Table, @ManyToOne, @Check."),
    ("repository/ReservaRepository.java", "22–48", "JPQL de disponibilidad y solapamiento."),
    ("repository/ServicioRepository.java", "30–34, 44–60", "Lock pesimista y NOT EXISTS."),
    ("resources/application.properties", "12–31", "Conexión PostgreSQL y ddl-auto."),
]
y = 2.38
for path, lines, note in refs:
    code_ref(s, 7.05, y, 5.35, path, lines, note=note, size=7.9)
    y += 0.90
text(s, "Mostrar en pgAdmin:  \\d reservas  →  PK, FK, CHECK, índices.", 7.05, 5.95, 5.3, 0.35, 8.2, TEAL, True)
text(s, "Constraint clave:  fecha_salida > fecha_entrada.  Índice: servicio + fechas.", 0.65, 6.55, 12.0, 0.3, 9, GRAY, True)
footer(s, 5)

# ============================================================
# 6. LUIS 1/2
# ============================================================
s = prs.slides.add_slide(BLANK)
bg(s, CREAM)
header(s, "Turno 3 · Luis · 4 minutos", "Una reserva, seis decisiones",
       "El corazón del sistema: validar, bloquear, contar y guardar dentro de una transacción.")

steps = [
    ("35", "@Transactional", "Todo o nada."),
    ("49–55", "Valida fechas", "Entrada y salida."),
    ("62", "findByIdParaReservar", "SELECT … FOR UPDATE."),
    ("70–75", "contarReservasSolapadas", "Si hay cruce → 409."),
    ("77–82", "Total", "noches × precio."),
    ("89–99", "save", "INSERT + commit."),
]
y = 1.85
for lines, title, desc in steps:
    card(s, 0.65, y, 4.85, 0.68)
    text(s, lines, 0.82, y + 0.20, 1.05, 0.22, 8.3, GOLD, True, "Menlo")
    text(s, title, 1.95, y + 0.12, 3.35, 0.22, 9.0, INK, True)
    text(s, desc, 1.95, y + 0.36, 3.35, 0.22, 7.8, GRAY)
    y += 0.78

# mini timeline: existing vs overlap
axis_y = 3.55
start_x, day_w = 5.75, 0.68
line(s, start_x, axis_y, start_x + 10 * day_w, axis_y, RGBColor(0xD6, 0xCE, 0xC0), 1.0)
for d in range(1, 11):
    x = start_x + (d - 1) * day_w
    line(s, x, axis_y - 0.05, x, axis_y + 0.05, RGBColor(0xD6, 0xCE, 0xC0), 0.8)
    text(s, str(d), x - 0.12, axis_y + 0.08, 0.24, 0.2, 6.8, GRAY, align=PP_ALIGN.CENTER)
text(s, "Existente [3, 6)", start_x + 2 * day_w, 2.24, 2.2, 0.22, 6.8, TEAL, True)
card(s, start_x + 2 * day_w, 2.52, 3 * day_w, 0.22, PALE_TEAL, TEAL, 0.03)
text(s, "Nueva [4, 5)", start_x + 3 * day_w + 0.78, 2.90, 1.5, 0.22, 6.8, RED, True)
card(s, start_x + 3 * day_w, 2.90, 1 * day_w, 0.20, PALE_RED, RED, 0.03)
text(s, "409", start_x + 3 * day_w + 0.02, 2.92, 0.64, 0.18, 6.4, RED, True, align=PP_ALIGN.CENTER)
text(s, "Rojo: se cruza", 10.55, 2.55, 1.8, 0.2, 7.0, RED, True)

rows = [
    ["Nueva", "Condición", "Resultado"],
    ["[4, 5)", "3 < 5  y  6 > 4", "409 · se cruza"],
    ["[1, 3)", "3 < 3  falso", "OK · libre"],
    ["[6, 8)", "6 > 6  falso", "OK · libre"],
]
simple_table(s, 5.75, 4.18, 6.80, 1.35, rows, widths=[1.2, 3.1, 2.5])
text(s, "Se cruzan si:  entradaExistente < salidaNueva  &&  salidaExistente > entradaNueva", 5.75, 5.68, 6.9, 0.25, 7.8, INK, True)
text(s, "Usa < y >, no <= ni >=: el día de salida queda libre.", 5.75, 5.95, 6.9, 0.25, 7.6, GRAY, True)
text(s, "Abrir:  ReservaService 35–75  ·  ReservaRepository 35–48  ·  ServicioRepository 30–34", 0.65, 6.80, 12.0, 0.25, 8.2, TEAL, True)
footer(s, 6)

# ============================================================
# 7. LUIS 2/2
# ============================================================
s = prs.slides.add_slide(BLANK)
bg(s, CREAM)
header(s, "Turno 3 · Luis · cierre", "El total se calcula; la reserva no se borra",
       "Tres ideas para cerrar: precio, cancelación y la última barrera de PostgreSQL.")

cards = [
    ("TOTAL", "ReservaService 77–82", "noches × precio. Angular nunca envía el total.", PALE_GOLD, GOLD),
    ("CANCELACIÓN", "ReservaService 119–144", "Dueño o admin, antes del check-in, una sola vez. Estado CANCELADA.", PALE_TEAL, TEAL),
    ("POSTGRESQL", "Reserva.java 10–14", "CHECK de fechas y estado; FK e índices. La base también protege.", PALE_RED, RED),
]
y = 1.85
for title, ref, desc, fill, color in cards:
    card(s, 0.65, y, 6.25, 1.25, fill, color)
    text(s, title, 0.90, y + 0.12, 2.4, 0.22, 8, color, True)
    code_ref(s, 0.90, y + 0.35, 5.6, ref.split()[0], ref.split()[-1], size=7.6)
    text(s, desc, 0.90, y + 0.72, 5.6, 0.42, 8.4, INK)
    y += 1.38

card(s, 7.20, 1.85, 5.50, 4.05, WHITE)
text(s, "Demo en 4 pasos", 7.45, 2.00, 2.5, 0.25, 8, TEAL, True)
demo = [
    ("1", "Login cliente"),
    ("2", "Reservar suite libre → 201"),
    ("3", "Repetir fechas → 409"),
    ("4", "Cancelar → CANCELADA"),
]
y = 2.40
for num, label in demo:
    circle(s, 7.45, y, 0.34, TEAL)
    text(s, num, 7.45, y + 0.08, 0.34, 0.14, 6.5, WHITE, True, align=PP_ALIGN.CENTER)
    text(s, label, 7.95, y + 0.03, 4.4, 0.28, 9.5, INK, True)
    y += 0.62
text(s, "Si algo falla:  curl  ·  psql  ·  capturas del manual.", 7.45, 5.10, 4.9, 0.35, 8.2, GRAY)
text(s, "“Datos íntegros, API segura y una transacción que impide la sobreventa.”", 0.65, 6.30, 12.0, 0.5, 13, TEAL, False, "Georgia")
footer(s, 7)

# ============================================================
# 8. CIERRE
# ============================================================
s = prs.slides.add_slide(BLANK)
bg(s, DARK)
text(s, "CIERRE · 30 SEGUNDOS", 0.65, 0.55, 6.0, 0.25, 9, GOLD, True)
text(s, "Gracias. ¿Preguntas?", 0.65, 0.95, 9.0, 0.8, 30, RGBColor(0xF7, 0xF2, 0xE7), False, "Georgia")
text(s, "La demo ya mostró lo importante: dos personas no pueden reservar la misma suite.", 0.68, 1.90, 9.8, 0.4, 11, RGBColor(0xB9, 0xCB, 0xC7))
steps = [
    ("01", "Datos", "PostgreSQL + JPA", "Cruz"),
    ("02", "API", "Spring Boot + DTO", "Sebastián"),
    ("03", "Regla", "Transacción + lock", "Luis"),
]
x = 0.65
for num, title, sub, who in steps:
    card(s, x, 2.85, 3.75, 1.55, RGBColor(0x14, 0x3F, 0x47), DARK_LINE)
    text(s, num, x + 0.20, 3.00, 0.5, 0.25, 9, GOLD, True)
    text(s, title, x + 0.20, 3.30, 3.2, 0.35, 16, RGBColor(0xF7, 0xF2, 0xE7), True, "Georgia")
    text(s, sub, x + 0.20, 3.75, 3.2, 0.25, 9, RGBColor(0xB9, 0xCB, 0xC7))
    text(s, who, x + 0.20, 4.02, 3.2, 0.22, 7.5, GOLD, True)
    x += 3.95
text(s, "Cierre: 16 pruebas  ·  PostgreSQL real  ·  deploy en Vercel + Render", 0.65, 5.10, 12.0, 0.35, 10, RGBColor(0xB9, 0xCB, 0xC7))
text(s, "“El frontend valida para el usuario; el backend decide por seguridad; PostgreSQL garantiza la integridad.”", 0.65, 5.75, 12.0, 0.7, 12, GOLD, False, "Georgia")
text(s, "andessuites · 2026", 0.65, 6.85, 4.0, 0.2, 7.5, RGBColor(0x7F, 0x95, 0x90))

notes = [
    "10 minutos: Sebastián 3, Cruz 3, Luis 4. No leer las diapositivas; son el mapa para ir a VSCode.",
    "Sebastián, 2 min de lógica: fechas, sin sobreventa, check-out exclusivo, total en servidor, cancelación e historial. No abrir código todavía.",
    "Mapa de código: no se lee. Cada uno abre su archivo y su línea. Sirve para que el jurado vea qué se va a explicar.",
    "Sebastián, 1 min de código: abrir Controller 26–45, Service 106–131, DTO 15–37 y SecurityConfig 52–86. Mostrar 201/400 y el rol ADMIN.",
    "Cruz, 3 min: Reserva 9–48, ReservaRepository 22–48, ServicioRepository 30–34 y 44–60, application.properties 12–31. Mostrar pgAdmin con \\d reservas.",
    "Luis, 4 min: ReservaService 35–75. Señalar validación de fechas 49–55, lock 62, solapamiento 70–75 y total 77–82. Provocar el 409 y explicar < y >.",
    "Luis, cierre: total 77–82, cancelación 119–144 y CHECK 10–14. Demo: reservar, repetir fechas, cancelar y mostrar el estado.",
    "Cierre: 16 pruebas, PostgreSQL real y deploy. Frase final y preguntas.",
]
for slide, note in zip(prs.slides, notes):
    slide.notes_slide.notes_text_frame.text = note

prs.save(PPTX)
print("PPTX:", PPTX)

# PDF con LibreOffice
subprocess.run(
    ["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(HERE), str(PPTX)],
    check=True,
    capture_output=True,
)
print("PDF:", HERE / "Presentacion_Logica_Negocio.pdf")

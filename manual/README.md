# Manual de exposición — Andes Suites

Este directorio contiene el manual visual que se entrega a los integrantes del equipo y se usa para estudiar la exposición.

## Archivos

| Archivo | Uso |
|---|---|
| `Manual_Exposicion_AndesSuites.pdf` | **PDF final** para enviar a Cruz y Sebastián. |
| `part1.html`, `part2.html`, `part3.html`, `part4.html` | Contenido editable del manual. |
| `style.css` | Diseño A4, colores y tablas. |
| `head.html`, `script.js` | Estructura HTML y resaltado de sintaxis. |
| `build_manual.py` | Genera `manual.html`, imprime el PDF con Edge y agrega bookmarks, metadatos y numeración. |
| `catalogo.png`, `login.png` | Capturas reales usadas en el manual. |
| `manual.html` | Versión web generada (se puede abrir en el navegador). |

## Regenerar el PDF

Requisitos en macOS:

```bash
python3 -m pip install --user pymupdf pillow
```

Microsoft Edge debe estar instalado en `/Applications/Microsoft Edge.app`. Luego:

```bash
cd ..
python3 manual/build_manual.py
```

El script lee los fragmentos de código directamente de `src/main/java/...` y `frontend/src/app/...` usando las líneas indicadas con marcadores `@@CODE|ruta|inicio|fin|resaltadas@@`. Si el código cambia de líneas, actualiza esos rangos en los archivos `part*.html`.

## Reparto de la exposición

| Parte | Quién | Tiempo | Peso | Tema |
|---|---|---|
| 1 | Cruz | 3 min | 3/10 | PostgreSQL, modelo relacional, entidades JPA y repositorios. |
| 2 | Sebastián | 3 min (2 lógica + 1 código) | 3/10 | Lógica de negocio, REST/CRUD/DTO y Angular como apoyo. |
| 3 | Luis | 4 min | 4/10 | Lógica de reservas, solapamiento, bloqueo pesimista, transacción y cierre. |

**Total: 10 minutos** = 2 min de lógica de negocio (Sebastián, al inicio) + 8 min de código (Cruz 3 + Sebastián 1 + Luis 4). Los pesos suman 3 + 3 + 4 = 10.

El guion minuto a minuto, las preguntas por bloque y el checklist están en las últimas páginas del PDF.

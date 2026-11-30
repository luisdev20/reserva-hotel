# Presentación breve — Lógica de negocio

Material de apoyo para la exposición de 10 minutos. La mayor parte de la presentación se hace mostrando el código en VSCode; estas diapositivas son el mapa.

## Archivos

| Archivo | Uso |
|---|---|
| `Presentacion_Logica_Negocio.pptx` | Versión editable en PowerPoint. Incluye notas del expositor. |
| `Presentacion_Logica_Negocio.pdf` | Versión para proyectar o enviar. |
| `build_presentation.py` | Genera el PPTX y el PDF. |

## Estructura

1. Portada y reparto: Sebastián 3 min, Cruz 3 min, Luis 4 min.
2. Reglas de negocio (2 min de Sebastián).
3. Mapa de código: qué archivo y qué líneas abre cada uno.
4. Sebastián: Controller → Service → DTO → SecurityConfig.
5. Cruz: entidad Reserva, repositorios JPQL y conexión PostgreSQL.
6. Luis: crear reserva, lock pesimista, solapamiento y total.
7. Luis: cancelación, CHECK de PostgreSQL y demo.
8. Cierre y preguntas.

## Regenerar

```bash
python3 -m pip install --user python-pptx
python3 build_presentation.py
```

Requiere LibreOffice (`soffice`) para generar el PDF.

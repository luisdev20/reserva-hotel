# Presentación — Lógica de negocio

Deck para proyectar durante la exposición. La mayor parte de la demostración se hace mostrando el código en VSCode; estas diapositivas solo presentan las reglas, la arquitectura y los puntos clave.

## Archivos

| Archivo | Uso |
|---|---|
| `Presentacion_Logica_Negocio.pdf` | Versión para proyectar. |
| `Presentacion_Logica_Negocio.pptx` | Versión editable en PowerPoint. |
| `build_presentation.py` | Genera el PPTX y el PDF. |

> El guion interno con turnos, tiempos y “qué abre cada uno” se comparte por separado. No se versiona en este repositorio público para no exponer la organización del equipo.

## Estructura

1. Portada: lógica de negocio y prevención de sobreventa.
2. Reglas de negocio.
3. Recorrido de una reserva: Angular → Controller → Service → Repository → PostgreSQL.
4. API REST y validación: Controller, Service, DTO y seguridad.
5. Modelo de datos y JPA.
6. Prevención de sobreventa: transacción, lock y solapamiento.
7. Total, cancelación e integridad en PostgreSQL.
8. Cierre y preguntas.

## Regenerar

```bash
python3 -m pip install --user python-pptx
python3 build_presentation.py
```

Requiere LibreOffice (`soffice`) para generar el PDF.

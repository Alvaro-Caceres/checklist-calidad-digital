# Checklist de Calidad Digital (demo de portafolio)

## La historia

El cumplimiento de buenas practicas se registraba en un libro de papel,
turno por turno. Al final del mes, alguien tenia que re-tipear todo ese
papel en una planilla Excel para sacar el indicador mensual — doble
trabajo, y cualquier error de transcripcion quedaba invisible hasta la
auditoria.

Esta app reemplaza el papel por un formulario digital por turno, y calcula
el indicador de cumplimiento en tiempo real, con alertas de incumplimientos
recientes para hacer seguimiento antes de que se acumulen.

> Datos 100% sinteticos generados por `seed_data.py`. Ningun dato, logo ni
> codigo de esta carpeta proviene de una empresa real.

## Que resuelve

- **Checklist por turno**: formulario con items agrupados por categoria
  (higiene, infraestructura, residuos, plagas, documentacion).
- **Dashboard de cumplimiento**: % de cumplimiento por categoria en los
  ultimos 30 dias, mas tendencia diaria.
- **Seguimiento de incumplimientos**: lista de los ultimos items que no
  cumplieron, con observacion y responsable, para gestionar el cierre.

## Stack

FastAPI + Jinja2 + HTMX + SQLite.

## Como correrlo

```bash
cd checklist-calidad-digital
uv venv
uv pip install -r requirements.txt
.venv\Scripts\python.exe seed_data.py
.venv\Scripts\uvicorn.exe main:app --reload
```

Abrir http://localhost:8000

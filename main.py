"""App de demo: Checklist de Calidad Digital.

Reemplaza un checklist de cumplimiento en papel por un formulario diario
por turno, con un dashboard mensual de indicadores de cumplimiento.

Datos 100% sinteticos, generados por seed_data.py.
"""
from datetime import datetime

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from database import db_session, init_db

app = FastAPI(title="Checklist de Calidad Digital - Demo de Portafolio")
templates = Jinja2Templates(directory="templates")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    with db_session() as conn:
        por_categoria = conn.execute(
            """SELECT i.categoria,
                      SUM(CASE WHEN r.cumple = 'Si' THEN 1 ELSE 0 END) AS cumple_si,
                      SUM(CASE WHEN r.cumple IN ('Si', 'No') THEN 1 ELSE 0 END) AS total
               FROM registros r JOIN items i ON i.id = r.item_id
               WHERE date(r.fecha) >= date('now', '-30 days')
               GROUP BY i.categoria
               ORDER BY i.categoria"""
        ).fetchall()

        tendencia = conn.execute(
            """SELECT r.fecha,
                      ROUND(100.0 * SUM(CASE WHEN r.cumple = 'Si' THEN 1 ELSE 0 END)
                            / NULLIF(SUM(CASE WHEN r.cumple IN ('Si', 'No') THEN 1 ELSE 0 END), 0), 1) AS pct
               FROM registros r
               WHERE date(r.fecha) >= date('now', '-14 days')
               GROUP BY r.fecha
               ORDER BY r.fecha"""
        ).fetchall()

        incumplimientos = conn.execute(
            """SELECT i.descripcion, r.fecha, r.turno, r.observacion, r.responsable
               FROM registros r JOIN items i ON i.id = r.item_id
               WHERE r.cumple = 'No'
               ORDER BY r.fecha DESC, r.id DESC
               LIMIT 10"""
        ).fetchall()

    resumen = []
    for fila in por_categoria:
        pct = round(100.0 * fila["cumple_si"] / fila["total"], 1) if fila["total"] else 0.0
        resumen.append({"categoria": fila["categoria"], "pct": pct})

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "resumen": resumen,
            "tendencia": tendencia,
            "incumplimientos": incumplimientos,
        },
    )


@app.get("/checklist", response_class=HTMLResponse)
def checklist_form(request: Request):
    with db_session() as conn:
        items = conn.execute("SELECT * FROM items ORDER BY categoria, codigo").fetchall()
    hoy = datetime.now().strftime("%Y-%m-%d")
    return templates.TemplateResponse(
        "checklist.html", {"request": request, "items": items, "hoy": hoy}
    )


@app.post("/checklist", response_class=HTMLResponse)
async def checklist_guardar(request: Request):
    form = await request.form()
    fecha = form.get("fecha")
    turno = form.get("turno")
    responsable = form.get("responsable")
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with db_session() as conn:
        items = conn.execute("SELECT id FROM items").fetchall()
        for item in items:
            item_id = item["id"]
            cumple = form.get(f"cumple_{item_id}", "NA")
            observacion = form.get(f"obs_{item_id}") or None
            conn.execute(
                """INSERT INTO registros
                   (item_id, fecha, turno, cumple, observacion, responsable, creado_en)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (item_id, fecha, turno, cumple, observacion, responsable, ahora),
            )

    return templates.TemplateResponse(
        "partials/checklist_guardado.html",
        {"request": request, "fecha": fecha, "turno": turno},
    )


@app.get("/historial", response_class=HTMLResponse)
def historial(request: Request):
    with db_session() as conn:
        registros = conn.execute(
            """SELECT r.fecha, r.turno, i.descripcion, r.cumple, r.observacion, r.responsable
               FROM registros r JOIN items i ON i.id = r.item_id
               ORDER BY r.fecha DESC, r.id DESC
               LIMIT 100"""
        ).fetchall()
    return templates.TemplateResponse(
        "historial.html", {"request": request, "registros": registros}
    )

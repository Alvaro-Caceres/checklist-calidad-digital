"""Genera datos de ejemplo 100% inventados para checklist-calidad-digital.

Ejecutar una vez para poblar checklist_calidad.db:
    python seed_data.py
"""
import random
from datetime import datetime, timedelta

from database import db_session, init_db

ITEMS = [
    ("HIG-01", "Uso correcto de cofia y mascarilla", "Higiene personal"),
    ("HIG-02", "Manos limpias y unas cortas sin esmalte", "Higiene personal"),
    ("HIG-03", "Uniforme limpio y en buen estado", "Higiene personal"),
    ("INF-01", "Pisos y paredes limpios, sin acumulacion de residuos", "Infraestructura"),
    ("INF-02", "Iluminacion adecuada en areas de proceso", "Infraestructura"),
    ("INF-03", "Puertas y cortinas de acceso en buen estado", "Infraestructura"),
    ("RES-01", "Residuos segregados correctamente", "Manejo de residuos"),
    ("RES-02", "Contenedores con tapa y rotulados", "Manejo de residuos"),
    ("PLA-01", "Sin evidencia de plagas en el area", "Control de plagas"),
    ("PLA-02", "Trampas y cebos en su lugar y vigentes", "Control de plagas"),
    ("DOC-01", "Registros del turno anterior completos", "Documentacion"),
    ("DOC-02", "Procedimientos vigentes disponibles en el area", "Documentacion"),
]

TURNOS = ["Manana", "Tarde", "Noche"]
RESPONSABLES = ["Supervisor A", "Supervisor B", "Supervisor C"]


def poblar():
    init_db()
    with db_session() as conn:
        existentes = conn.execute("SELECT COUNT(*) AS n FROM items").fetchone()["n"]
        if existentes:
            print("Ya hay datos cargados, no se vuelve a poblar.")
            return

        item_ids = []
        for codigo, descripcion, categoria in ITEMS:
            cur = conn.execute(
                "INSERT INTO items (codigo, descripcion, categoria) VALUES (?, ?, ?)",
                (codigo, descripcion, categoria),
            )
            item_ids.append(cur.lastrowid)

        hoy = datetime.now().date()
        total = 0
        for dias_atras in range(60, -1, -1):
            fecha = hoy - timedelta(days=dias_atras)
            for turno in TURNOS:
                responsable = random.choice(RESPONSABLES)
                for item_id in item_ids:
                    # ~92% de cumplimiento promedio, con algo de variacion
                    cumple = "Si" if random.random() < 0.92 else "No"
                    observacion = None
                    if cumple == "No":
                        observacion = random.choice(
                            [
                                "Corregido en el momento",
                                "Se genera ticket de mantencion",
                                "Pendiente de seguimiento",
                            ]
                        )
                    conn.execute(
                        """INSERT INTO registros
                           (item_id, fecha, turno, cumple, observacion, responsable, creado_en)
                           VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (
                            item_id,
                            fecha.strftime("%Y-%m-%d"),
                            turno,
                            cumple,
                            observacion,
                            responsable,
                            fecha.strftime("%Y-%m-%d") + " 08:00:00",
                        ),
                    )
                    total += 1

        print(f"Listo: {len(item_ids)} items, {total} registros en 61 dias x 3 turnos.")


if __name__ == "__main__":
    poblar()

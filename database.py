"""Base de datos para checklist-calidad-digital.

Tablas:
- items: catalogo de puntos de verificacion (categoria + descripcion)
- registros: resultado de cada item, por fecha y turno
"""
import sqlite3
from contextlib import contextmanager

DB_PATH = "checklist_calidad.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT UNIQUE NOT NULL,
    descripcion TEXT NOT NULL,
    categoria TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS registros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL REFERENCES items(id),
    fecha TEXT NOT NULL,
    turno TEXT NOT NULL,
    cumple TEXT NOT NULL CHECK(cumple IN ('Si', 'No', 'NA')),
    observacion TEXT,
    responsable TEXT NOT NULL,
    creado_en TEXT NOT NULL
);
"""


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)


@contextmanager
def db_session():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

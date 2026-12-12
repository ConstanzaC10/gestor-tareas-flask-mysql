"""Configuración de pruebas.

Las pruebas usan SQLite en memoria para no necesitar un servidor MySQL.
El adaptador traduce los parámetros %s de PyMySQL a los ? de SQLite.
"""

import os
import sqlite3
import sys
import types

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Si PyMySQL no está instalado, se usa un módulo vacío: las pruebas no lo necesitan.
try:
    import pymysql  # noqa: F401
except ImportError:  # pragma: no cover
    falso = types.ModuleType("pymysql")
    falso.connect = None
    cursores = types.ModuleType("pymysql.cursors")
    cursores.DictCursor = object
    falso.cursors = cursores
    sys.modules["pymysql"] = falso
    sys.modules["pymysql.cursors"] = cursores

from app import create_app  # noqa: E402

ESQUEMA = """
CREATE TABLE tareas (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  titulo TEXT NOT NULL,
  descripcion TEXT,
  estado TEXT NOT NULL DEFAULT 'pendiente'
    CHECK (estado IN ('pendiente', 'en_progreso', 'completada')),
  prioridad TEXT NOT NULL DEFAULT 'media'
    CHECK (prioridad IN ('baja', 'media', 'alta')),
  fecha_limite TEXT,
  creada_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


class CursorSQLite:
    def __init__(self, conn):
        self._cur = conn.cursor()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self._cur.close()

    def execute(self, sql, params=()):
        self._cur.execute(sql.replace("%s", "?"), [
            p.isoformat() if hasattr(p, "isoformat") else p for p in params
        ])

    def fetchall(self):
        return [dict(fila) for fila in self._cur.fetchall()]

    def fetchone(self):
        fila = self._cur.fetchone()
        return dict(fila) if fila else None

    @property
    def lastrowid(self):
        return self._cur.lastrowid

    @property
    def rowcount(self):
        return self._cur.rowcount


class ConexionSQLite:
    def __init__(self, conn):
        self._conn = conn

    def cursor(self):
        return CursorSQLite(self._conn)

    def close(self):
        pass  # la base en memoria vive durante toda la prueba


@pytest.fixture
def base():
    conn = sqlite3.connect(":memory:", check_same_thread=False, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.executescript(ESQUEMA)
    yield ConexionSQLite(conn)
    conn.close()


@pytest.fixture
def cliente(base):
    app = create_app(get_connection=lambda: base)
    app.config["TESTING"] = True
    return app.test_client()

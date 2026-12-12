"""Conexión a la base de datos MySQL y consultas SQL de las tareas."""

import os

import pymysql
from pymysql.cursors import DictCursor

ESTADOS = ("pendiente", "en_progreso", "completada")
PRIORIDADES = ("baja", "media", "alta")


def get_connection():
    """Abre una conexión a MySQL con los datos del archivo .env."""
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "gestor_tareas"),
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=True,
    )


def listar_tareas(conn, estado=None, prioridad=None, buscar=None):
    """Devuelve las tareas, con filtros opcionales por estado, prioridad y texto."""
    sql = (
        "SELECT id, titulo, descripcion, estado, prioridad, fecha_limite, creada_en "
        "FROM tareas WHERE 1=1"
    )
    params = []
    if estado:
        sql += " AND estado = %s"
        params.append(estado)
    if prioridad:
        sql += " AND prioridad = %s"
        params.append(prioridad)
    if buscar:
        sql += " AND (titulo LIKE %s OR descripcion LIKE %s)"
        params.extend([f"%{buscar}%", f"%{buscar}%"])
    # Primero las no completadas, luego por prioridad y fecha límite
    sql += (
        " ORDER BY CASE estado WHEN 'completada' THEN 1 ELSE 0 END,"
        " CASE prioridad WHEN 'alta' THEN 0 WHEN 'media' THEN 1 ELSE 2 END,"
        " CASE WHEN fecha_limite IS NULL THEN 1 ELSE 0 END, fecha_limite, id"
    )
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def contar_por_estado(conn):
    """Cuenta cuántas tareas hay en cada estado."""
    with conn.cursor() as cur:
        cur.execute("SELECT estado, COUNT(*) AS total FROM tareas GROUP BY estado")
        filas = cur.fetchall()
    conteo = {estado: 0 for estado in ESTADOS}
    for fila in filas:
        conteo[fila["estado"]] = fila["total"]
    return conteo


def obtener_tarea(conn, tarea_id):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, titulo, descripcion, estado, prioridad, fecha_limite "
            "FROM tareas WHERE id = %s",
            (tarea_id,),
        )
        return cur.fetchone()


def crear_tarea(conn, datos):
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO tareas (titulo, descripcion, estado, prioridad, fecha_limite) "
            "VALUES (%s, %s, %s, %s, %s)",
            (
                datos["titulo"],
                datos["descripcion"],
                datos["estado"],
                datos["prioridad"],
                datos["fecha_limite"],
            ),
        )
        return cur.lastrowid


def actualizar_tarea(conn, tarea_id, datos):
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE tareas SET titulo = %s, descripcion = %s, estado = %s, "
            "prioridad = %s, fecha_limite = %s WHERE id = %s",
            (
                datos["titulo"],
                datos["descripcion"],
                datos["estado"],
                datos["prioridad"],
                datos["fecha_limite"],
                tarea_id,
            ),
        )
        return cur.rowcount


def cambiar_estado(conn, tarea_id, estado):
    with conn.cursor() as cur:
        cur.execute("UPDATE tareas SET estado = %s WHERE id = %s", (estado, tarea_id))
        return cur.rowcount


def eliminar_tarea(conn, tarea_id):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM tareas WHERE id = %s", (tarea_id,))
        return cur.rowcount

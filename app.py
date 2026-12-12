"""Gestor de tareas: aplicación web CRUD con Flask y MySQL."""

import os
from datetime import date

from dotenv import load_dotenv
from flask import Flask, abort, flash, g, redirect, render_template, request, url_for

import db

load_dotenv()

ETIQUETAS_ESTADO = {
    "pendiente": "Pendiente",
    "en_progreso": "En progreso",
    "completada": "Completada",
}
ETIQUETAS_PRIORIDAD = {"baja": "Baja", "media": "Media", "alta": "Alta"}


def create_app(get_connection=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "cambia-esta-clave")
    conectar = get_connection or db.get_connection

    def conexion():
        if "conn" not in g:
            g.conn = conectar()
        return g.conn

    @app.teardown_appcontext
    def cerrar_conexion(_error):
        conn = g.pop("conn", None)
        if conn is not None:
            conn.close()

    @app.context_processor
    def etiquetas():
        return {
            "ETIQUETAS_ESTADO": ETIQUETAS_ESTADO,
            "ETIQUETAS_PRIORIDAD": ETIQUETAS_PRIORIDAD,
            "hoy": date.today(),
        }

    @app.template_filter("fecha")
    def formatear_fecha(valor):
        if not valor:
            return ""
        if isinstance(valor, str):
            valor = date.fromisoformat(valor[:10])
        return valor.strftime("%d-%m-%Y")

    @app.template_filter("vencida")
    def esta_vencida(tarea):
        fecha = tarea.get("fecha_limite")
        if not fecha or tarea["estado"] == "completada":
            return False
        if isinstance(fecha, str):
            fecha = date.fromisoformat(fecha[:10])
        return fecha < date.today()

    @app.route("/")
    def index():
        estado = request.args.get("estado") or None
        prioridad = request.args.get("prioridad") or None
        buscar = (request.args.get("buscar") or "").strip() or None
        if estado not in (None, *db.ESTADOS):
            estado = None
        if prioridad not in (None, *db.PRIORIDADES):
            prioridad = None
        tareas = db.listar_tareas(conexion(), estado, prioridad, buscar)
        conteo = db.contar_por_estado(conexion())
        return render_template(
            "index.html",
            tareas=tareas,
            conteo=conteo,
            filtros={"estado": estado, "prioridad": prioridad, "buscar": buscar or ""},
        )

    @app.route("/tareas/nueva", methods=["GET", "POST"])
    def nueva_tarea():
        if request.method == "POST":
            datos, errores = validar_formulario(request.form)
            if errores:
                for error in errores:
                    flash(error, "error")
                return render_template("form.html", tarea=datos, modo="nueva"), 400
            db.crear_tarea(conexion(), datos)
            flash("Tarea creada.", "ok")
            return redirect(url_for("index"))
        return render_template("form.html", tarea=valores_por_defecto(), modo="nueva")

    @app.route("/tareas/<int:tarea_id>/editar", methods=["GET", "POST"])
    def editar_tarea(tarea_id):
        tarea = db.obtener_tarea(conexion(), tarea_id)
        if tarea is None:
            abort(404)
        if request.method == "POST":
            datos, errores = validar_formulario(request.form)
            if errores:
                for error in errores:
                    flash(error, "error")
                datos["id"] = tarea_id
                return render_template("form.html", tarea=datos, modo="editar"), 400
            db.actualizar_tarea(conexion(), tarea_id, datos)
            flash("Tarea actualizada.", "ok")
            return redirect(url_for("index"))
        return render_template("form.html", tarea=tarea, modo="editar")

    @app.post("/tareas/<int:tarea_id>/estado")
    def actualizar_estado(tarea_id):
        estado = request.form.get("estado")
        if estado not in db.ESTADOS:
            abort(400)
        if db.cambiar_estado(conexion(), tarea_id, estado) == 0:
            abort(404)
        flash(f"Estado cambiado a {ETIQUETAS_ESTADO[estado].lower()}.", "ok")
        return redirect(request.referrer or url_for("index"))

    @app.post("/tareas/<int:tarea_id>/eliminar")
    def eliminar(tarea_id):
        if db.eliminar_tarea(conexion(), tarea_id) == 0:
            abort(404)
        flash("Tarea eliminada.", "ok")
        return redirect(url_for("index"))

    @app.errorhandler(404)
    def no_encontrada(_error):
        return render_template("404.html"), 404

    return app


def valores_por_defecto():
    return {
        "titulo": "",
        "descripcion": "",
        "estado": "pendiente",
        "prioridad": "media",
        "fecha_limite": "",
    }


def validar_formulario(form):
    """Limpia y valida los datos del formulario. Devuelve (datos, errores)."""
    errores = []
    titulo = (form.get("titulo") or "").strip()
    descripcion = (form.get("descripcion") or "").strip()
    estado = form.get("estado") or "pendiente"
    prioridad = form.get("prioridad") or "media"
    fecha_texto = (form.get("fecha_limite") or "").strip()

    if not titulo:
        errores.append("El título es obligatorio.")
    elif len(titulo) > 120:
        errores.append("El título no puede superar los 120 caracteres.")
    if len(descripcion) > 1000:
        errores.append("La descripción no puede superar los 1000 caracteres.")
    if estado not in db.ESTADOS:
        errores.append("El estado no es válido.")
    if prioridad not in db.PRIORIDADES:
        errores.append("La prioridad no es válida.")

    fecha_limite = None
    if fecha_texto:
        try:
            fecha_limite = date.fromisoformat(fecha_texto)
        except ValueError:
            errores.append("La fecha límite no es válida.")

    datos = {
        "titulo": titulo,
        "descripcion": descripcion or None,
        "estado": estado,
        "prioridad": prioridad,
        "fecha_limite": fecha_limite,
    }
    return datos, errores


if __name__ == "__main__":
    create_app().run(debug=os.getenv("FLASK_DEBUG") == "1")

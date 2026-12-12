from datetime import date, timedelta

import db


def crear(cliente, **campos):
    datos = {"titulo": "Tarea de prueba", "estado": "pendiente", "prioridad": "media"}
    datos.update(campos)
    return cliente.post("/tareas/nueva", data=datos, follow_redirects=True)


def test_inicio_sin_tareas(cliente):
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert "No hay tareas que coincidan" in respuesta.get_data(as_text=True)


def test_crear_tarea(cliente, base):
    respuesta = crear(cliente, titulo="Estudiar SQL", prioridad="alta")
    html = respuesta.get_data(as_text=True)
    assert "Tarea creada." in html
    assert "Estudiar SQL" in html
    assert db.listar_tareas(base)[0]["prioridad"] == "alta"


def test_titulo_obligatorio(cliente, base):
    respuesta = cliente.post("/tareas/nueva", data={"titulo": "   "})
    assert respuesta.status_code == 400
    assert "El título es obligatorio." in respuesta.get_data(as_text=True)
    assert db.listar_tareas(base) == []


def test_valores_invalidos(cliente):
    respuesta = cliente.post(
        "/tareas/nueva",
        data={"titulo": "X", "estado": "inventado", "prioridad": "urgente", "fecha_limite": "31-02-2026"},
    )
    html = respuesta.get_data(as_text=True)
    assert respuesta.status_code == 400
    assert "El estado no es válido." in html
    assert "La prioridad no es válida." in html
    assert "La fecha límite no es válida." in html


def test_editar_tarea(cliente, base):
    crear(cliente, titulo="Original")
    tarea_id = db.listar_tareas(base)[0]["id"]
    respuesta = cliente.post(
        f"/tareas/{tarea_id}/editar",
        data={"titulo": "Editada", "estado": "en_progreso", "prioridad": "baja"},
        follow_redirects=True,
    )
    assert "Tarea actualizada." in respuesta.get_data(as_text=True)
    tarea = db.obtener_tarea(base, tarea_id)
    assert tarea["titulo"] == "Editada"
    assert tarea["estado"] == "en_progreso"


def test_completar_y_reabrir(cliente, base):
    crear(cliente)
    tarea_id = db.listar_tareas(base)[0]["id"]
    cliente.post(f"/tareas/{tarea_id}/estado", data={"estado": "completada"})
    assert db.obtener_tarea(base, tarea_id)["estado"] == "completada"
    cliente.post(f"/tareas/{tarea_id}/estado", data={"estado": "pendiente"})
    assert db.obtener_tarea(base, tarea_id)["estado"] == "pendiente"


def test_eliminar_tarea(cliente, base):
    crear(cliente)
    tarea_id = db.listar_tareas(base)[0]["id"]
    respuesta = cliente.post(f"/tareas/{tarea_id}/eliminar", follow_redirects=True)
    assert "Tarea eliminada." in respuesta.get_data(as_text=True)
    assert db.obtener_tarea(base, tarea_id) is None


def test_tarea_inexistente_da_404(cliente):
    assert cliente.get("/tareas/999/editar").status_code == 404
    assert cliente.post("/tareas/999/eliminar").status_code == 404


def test_filtros_y_busqueda(cliente, base):
    crear(cliente, titulo="Comprar café", prioridad="baja")
    crear(cliente, titulo="Preparar entrevista", prioridad="alta", descripcion="Repasar SQL")
    assert [t["titulo"] for t in db.listar_tareas(base, prioridad="alta")] == ["Preparar entrevista"]
    assert [t["titulo"] for t in db.listar_tareas(base, buscar="sql")] == ["Preparar entrevista"]
    html = cliente.get("/?prioridad=baja").get_data(as_text=True)
    assert "Comprar café" in html and "Preparar entrevista" not in html


def test_orden_pone_completadas_al_final(cliente, base):
    crear(cliente, titulo="Hecha", prioridad="alta", estado="completada")
    crear(cliente, titulo="Baja", prioridad="baja")
    crear(cliente, titulo="Alta", prioridad="alta")
    assert [t["titulo"] for t in db.listar_tareas(base)] == ["Alta", "Baja", "Hecha"]


def test_conteo_y_vencidas(cliente, base):
    ayer = (date.today() - timedelta(days=1)).isoformat()
    crear(cliente, titulo="Atrasada", fecha_limite=ayer)
    crear(cliente, titulo="Lista", estado="completada")
    assert db.contar_por_estado(base) == {"pendiente": 1, "en_progreso": 0, "completada": 1}
    assert "Vencida" in cliente.get("/").get_data(as_text=True)

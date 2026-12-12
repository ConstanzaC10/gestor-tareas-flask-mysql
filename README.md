# Gestor de Tareas · Flask + MySQL

Aplicación web para organizar tareas con un **CRUD completo** (crear, leer, actualizar y eliminar), hecha con **Python (Flask)** y una base de datos **MySQL**.

![Lista de tareas](docs/captura-lista.png)

## Funcionalidades

- Crear, editar y eliminar tareas con título, descripción, estado, prioridad y fecha límite.
- Marcar tareas como completadas o reabrirlas con un clic.
- Filtrar por estado y prioridad, y buscar por texto en el título o la descripción.
- Resumen con la cantidad de tareas pendientes, en progreso y completadas.
- Aviso visual para las tareas vencidas.
- Orden automático: primero las pendientes de mayor prioridad y fecha más cercana.
- Validación de datos en el servidor, con mensajes de error claros.

## Tecnologías

| Capa | Tecnología |
|---|---|
| Backend | Python 3, Flask |
| Base de datos | MySQL 8 (consultas SQL con PyMySQL) |
| Frontend | HTML, Jinja2, CSS (diseño responsivo) |
| Pruebas | pytest |

## Estructura

```
gestor-tareas/
├── app.py            # Rutas de Flask y validación de formularios
├── db.py             # Conexión a MySQL y consultas SQL
├── schema.sql        # Creación de la base de datos y datos de ejemplo
├── templates/        # Vistas HTML (Jinja2)
├── static/style.css  # Estilos
├── tests/            # Pruebas automáticas con pytest
├── requirements.txt
└── .env.example      # Variables de entorno de ejemplo
```

## Cómo ejecutarlo

Necesitas **Python 3.10+** y **MySQL 8**.

1. Clona el repositorio:
   ```bash
   git clone https://github.com/ConstanzaC10/gestor-tareas-flask-mysql.git
   cd gestor-tareas-flask-mysql
   ```
2. Crea un entorno virtual e instala las dependencias:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   pip install -r requirements.txt
   ```
3. Crea la base de datos y la tabla (incluye datos de ejemplo):
   ```bash
   mysql -u root -p < schema.sql
   ```
4. Copia `.env.example` como `.env` y completa tu usuario y clave de MySQL.
5. Inicia la aplicación:
   ```bash
   python app.py
   ```
   Abre http://127.0.0.1:5000 en tu navegador.

## Pruebas

Las pruebas usan SQLite en memoria, así que no necesitan un servidor MySQL:

```bash
pytest
```

![Editar una tarea](docs/captura-formulario.png)

## Modelo de datos

Tabla `tareas`:

| Campo | Tipo | Descripción |
|---|---|---|
| id | INT, PK, autoincremental | Identificador |
| titulo | VARCHAR(120) | Obligatorio |
| descripcion | VARCHAR(1000) | Opcional |
| estado | ENUM | pendiente, en_progreso o completada |
| prioridad | ENUM | baja, media o alta |
| fecha_limite | DATE | Opcional |
| creada_en / actualizada_en | TIMESTAMP | Se completan solas |

## Autora

**Constanza Contreras Alarcón** · Estudiante de Ingeniería en Informática (INACAP)

- GitHub: [ConstanzaC10](https://github.com/ConstanzaC10)
- LinkedIn: [constanza-contrerasalarcon](https://www.linkedin.com/in/constanza-contrerasalarcon)

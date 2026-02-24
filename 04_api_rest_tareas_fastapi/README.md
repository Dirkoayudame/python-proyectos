# API REST de Tareas (Completo)

Proyecto funcional con backend `FastAPI`, persistencia en `SQLite` y autenticacion con `JWT`.

## Incluye

- Registro y login de usuarios.
- Token JWT tipo Bearer.
- CRUD de tareas por usuario.
- Edicion completa de tarea desde frontend (incluye quitar fecha limite).
- Frontend en Streamlit consumiendo el API.
- Documentacion OpenAPI en `/docs`.

## Requisitos

```bash
pip install -r requirements.txt
```

## Ejecutar backend

```bash
cd 04_api_rest_tareas_fastapi
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

## Ejecutar frontend

En otra terminal:

```bash
cd 04_api_rest_tareas_fastapi
streamlit run main.py
```

## Variables opcionales

- `TASKS_JWT_SECRET`: secreto para firma JWT.

## Endpoints

- `GET /health`
- `POST /auth/register`
- `POST /auth/login`
- `GET /tasks`
- `POST /tasks`
- `PUT /tasks/{task_id}`
- `DELETE /tasks/{task_id}`

## Pruebas

```bash
cd 04_api_rest_tareas_fastapi
pytest -q
```

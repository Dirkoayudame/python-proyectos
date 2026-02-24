from __future__ import annotations

import datetime as dt

import requests
import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="API REST de Tareas", page_icon="🧩", layout="wide")

apply_theme()

st.markdown(
    """
    <style>
      .main {background: var(--background-color);} 
      .card {
        border: 1px solid color-mix(in srgb, var(--text-color) 16%, transparent);
        border-radius: 14px;
        background: var(--secondary-background-color);
        color: var(--text-color);
        padding: 14px;
      }
      .muted {color: var(--text-color); opacity: 0.76; font-size: 0.9rem;}
      .pill {
        padding: 2px 10px;
        border-radius: 999px;
        background: color-mix(in srgb, var(--primary-color) 20%, var(--secondary-background-color));
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("API REST de Tareas")
st.caption("Frontend Streamlit conectado a FastAPI + SQLite + JWT")


def api_call(method: str, base_url: str, path: str, token: str | None = None, **kwargs):
    headers = kwargs.pop("headers", {})
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        response = requests.request(method, f"{base_url}{path}", headers=headers, timeout=10, **kwargs)
    except requests.RequestException as exc:
        return False, None, f"No se pudo conectar al API: {exc}"

    if response.status_code == 204:
        return True, {}, None

    try:
        payload = response.json()
    except ValueError:
        payload = {"detail": response.text}

    if response.status_code >= 400:
        return False, payload, payload.get("detail", "Error del API")

    return True, payload, None


if "api_url" not in st.session_state:
    st.session_state.api_url = "http://127.0.0.1:8000"
if "token" not in st.session_state:
    st.session_state.token = ""
if "username" not in st.session_state:
    st.session_state.username = ""

with st.sidebar:
    st.subheader("Configuracion API")
    st.session_state.api_url = st.text_input("Base URL", value=st.session_state.api_url).rstrip("/")

    if st.button("Probar conexion", width="stretch"):
        ok, data, err = api_call("GET", st.session_state.api_url, "/health")
        if ok:
            st.success(f"API activa: {data.get('service', 'ok')}")
        else:
            st.error(err)

    st.divider()
    if st.session_state.token:
        st.success(f"Sesion activa: {st.session_state.username}")
        if st.button("Cerrar sesion", width="stretch"):
            st.session_state.token = ""
            st.session_state.username = ""
            st.rerun()
    else:
        empty_state("Sesion requerida", "Necesitas iniciar sesion para gestionar tareas.", "Registra usuario o entra con tus credenciales.")

if not st.session_state.token:
    left, right = st.columns(2)

    with left:
        st.markdown("### Registro")
        with st.form("register_form"):
            reg_user = st.text_input("Usuario", key="reg_user")
            reg_pass = st.text_input("Password", type="password", key="reg_pass")
            reg_submit = st.form_submit_button("Crear cuenta", width="stretch")

        if reg_submit:
            ok, _, err = api_call(
                "POST",
                st.session_state.api_url,
                "/auth/register",
                json={"username": reg_user.strip(), "password": reg_pass},
            )
            if ok:
                st.success("Cuenta creada. Ahora inicia sesion.")
            else:
                st.error(err)

    with right:
        st.markdown("### Login")
        with st.form("login_form"):
            log_user = st.text_input("Usuario", key="log_user")
            log_pass = st.text_input("Password", type="password", key="log_pass")
            log_submit = st.form_submit_button("Entrar", width="stretch")

        if log_submit:
            ok, data, err = api_call(
                "POST",
                st.session_state.api_url,
                "/auth/login",
                json={"username": log_user.strip(), "password": log_pass},
            )
            if ok:
                st.session_state.token = data["access_token"]
                st.session_state.username = log_user.strip()
                st.rerun()
            else:
                st.error(err)

    st.warning("Para arrancar el backend: `uvicorn api:app --reload --port 8000` dentro de `04_api_rest_tareas_fastapi`.")
    st.stop()

st.markdown("### Nueva tarea")
with st.form("new_task_form", clear_on_submit=True):
    title = st.text_input("Titulo")
    description = st.text_area("Descripcion", max_chars=500)
    c1, c2 = st.columns(2)
    priority = c1.selectbox("Prioridad", ["Alta", "Media", "Baja"], index=1)
    due_enabled = c2.checkbox("Agregar fecha limite")
    due_date = st.date_input("Fecha limite", value=dt.date.today() + dt.timedelta(days=3), disabled=not due_enabled)
    create_submit = st.form_submit_button("Guardar tarea", width="stretch")

if create_submit and title.strip():
    payload = {
        "title": title.strip(),
        "description": description.strip(),
        "priority": priority,
        "due_date": due_date.isoformat() if due_enabled else None,
    }
    ok, _, err = api_call("POST", st.session_state.api_url, "/tasks", token=st.session_state.token, json=payload)
    if ok:
        st.success("Tarea creada")
    else:
        st.error(err)

ok, tasks, err = api_call("GET", st.session_state.api_url, "/tasks", token=st.session_state.token)
if not ok:
    st.error(err)
    st.stop()

st.markdown("### Tus tareas")
if not tasks:
    empty_state("Sin tareas", "No hay tareas registradas.", "Usa el formulario Nueva tarea para crear la primera.")
    st.stop()

status_filter = st.radio("Filtrar por estado", ["Todas", "Pendiente", "Completada"], horizontal=True)
if status_filter != "Todas":
    tasks = [t for t in tasks if t.get("status") == status_filter]

for task in tasks:
    border_color = {"Alta": "#ef4444", "Media": "#f59e0b", "Baja": "#10b981"}.get(task["priority"], "#3b82f6")
    st.markdown(
        f"""
        <div class='card' style='border-left: 6px solid {border_color}; margin-bottom: 10px;'>
          <b>{task['title']}</b>
          <div class='muted'>{task['description'] or 'Sin descripcion'}</div>
          <div class='muted'>
            <span class='pill'>Prioridad: {task['priority']}</span>
            <span class='pill'>Estado: {task['status']}</span>
            <span class='pill'>Fecha: {task['due_date'] or 'Sin fecha'}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    a, b = st.columns([1, 1])
    with a:
        new_status = "Completada" if task["status"] == "Pendiente" else "Pendiente"
        if st.button("Toggle estado", key=f"toggle_{task['id']}", width="stretch"):
            ok, _, err = api_call(
                "PUT",
                st.session_state.api_url,
                f"/tasks/{task['id']}",
                token=st.session_state.token,
                json={"status": new_status},
            )
            if ok:
                st.rerun()
            else:
                st.error(err)

    with b:
        if st.button("Borrar", key=f"del_{task['id']}", width="stretch"):
            ok, _, err = api_call(
                "DELETE",
                st.session_state.api_url,
                f"/tasks/{task['id']}",
                token=st.session_state.token,
            )
            if ok:
                st.rerun()
            else:
                st.error(err)

    current_due = dt.date.today() + dt.timedelta(days=3)
    if task["due_date"]:
        current_due = dt.date.fromisoformat(task["due_date"])

    with st.expander(f"Editar tarea #{task['id']}"):
        with st.form(f"edit_form_{task['id']}"):
            edit_title = st.text_input("Titulo", value=task["title"], key=f"edit_title_{task['id']}")
            edit_description = st.text_area(
                "Descripcion",
                value=task["description"],
                key=f"edit_desc_{task['id']}",
                max_chars=500,
            )
            e1, e2, e3 = st.columns(3)
            edit_priority = e1.selectbox(
                "Prioridad",
                ["Alta", "Media", "Baja"],
                index=["Alta", "Media", "Baja"].index(task["priority"]),
                key=f"edit_priority_{task['id']}",
            )
            edit_status = e2.selectbox(
                "Estado",
                ["Pendiente", "Completada"],
                index=["Pendiente", "Completada"].index(task["status"]),
                key=f"edit_status_{task['id']}",
            )
            clear_due = e3.checkbox(
                "Quitar fecha limite",
                value=task["due_date"] is None,
                key=f"clear_due_{task['id']}",
            )
            edit_due = st.date_input(
                "Fecha limite",
                value=current_due,
                disabled=clear_due,
                key=f"edit_due_{task['id']}",
            )
            edit_submit = st.form_submit_button("Guardar cambios", width="stretch")

        if edit_submit:
            payload = {
                "title": edit_title.strip(),
                "description": edit_description.strip(),
                "priority": edit_priority,
                "status": edit_status,
                "due_date": None if clear_due else edit_due.isoformat(),
                "clear_due_date": clear_due,
            }
            ok, _, err = api_call(
                "PUT",
                st.session_state.api_url,
                f"/tasks/{task['id']}",
                token=st.session_state.token,
                json=payload,
            )
            if ok:
                st.success("Tarea actualizada")
                st.rerun()
            else:
                st.error(err)

st.caption("Documentacion del API: /docs")

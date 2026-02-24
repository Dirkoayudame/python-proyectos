import datetime as dt
import uuid

import pandas as pd
import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="Todo Moderno", page_icon="✅", layout="wide")

apply_theme()

st.markdown(
    """
    <style>
        .main {background: var(--background-color);} 
        .block-container {padding-top: 1.5rem;}
        .metric-box {
            border: 1px solid color-mix(in srgb, var(--text-color) 16%, transparent);
            border-radius: 14px;
            padding: 12px;
            background: var(--secondary-background-color);
            color: var(--text-color);
        }
        .task-card {
            border: 1px solid color-mix(in srgb, var(--text-color) 16%, transparent);
            border-left: 6px solid #3b82f6;
            border-radius: 14px;
            padding: 12px;
            background: var(--secondary-background-color);
            color: var(--text-color);
            margin-bottom: 10px;
        }
        .small {color: var(--text-color); opacity: 0.78; font-size: 0.9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Todo Moderno")
st.caption("Lista de tareas con vista visual para portafolio")

if "tasks" not in st.session_state:
    st.session_state.tasks = [
        {
            "id": str(uuid.uuid4())[:8],
            "title": "Preparar README del proyecto",
            "category": "Portafolio",
            "priority": "Alta",
            "due_date": dt.date.today() + dt.timedelta(days=2),
            "done": False,
        },
        {
            "id": str(uuid.uuid4())[:8],
            "title": "Subir demo a Streamlit Cloud",
            "category": "Deploy",
            "priority": "Media",
            "due_date": dt.date.today() + dt.timedelta(days=4),
            "done": False,
        },
    ]

with st.sidebar:
    st.subheader("Nueva tarea")
    with st.form("new_task", clear_on_submit=True):
        title = st.text_input("Título")
        category = st.selectbox("Categoría", ["Portafolio", "Trabajo", "Estudio", "Personal", "Deploy"])
        priority = st.selectbox("Prioridad", ["Alta", "Media", "Baja"])
        due_date = st.date_input("Fecha límite", value=dt.date.today() + dt.timedelta(days=3))
        add = st.form_submit_button("Agregar")

    if add and title.strip():
        st.session_state.tasks.append(
            {
                "id": str(uuid.uuid4())[:8],
                "title": title.strip(),
                "category": category,
                "priority": priority,
                "due_date": due_date,
                "done": False,
            }
        )
        st.success("Tarea agregada")

    st.divider()
    st.subheader("Filtros")
    status_filter = st.radio("Estado", ["Todas", "Pendientes", "Completadas"], horizontal=True)
    category_filter = st.multiselect(
        "Categorías",
        options=sorted({t["category"] for t in st.session_state.tasks}),
        default=sorted({t["category"] for t in st.session_state.tasks}),
    )

    if st.button("Limpiar completadas", use_container_width=True):
        st.session_state.tasks = [t for t in st.session_state.tasks if not t["done"]]
        st.rerun()

df = pd.DataFrame(st.session_state.tasks)
if df.empty:
    empty_state("Sin tareas", "Aun no tienes tareas.", "Agrega la primera desde el panel izquierdo para comenzar.")
    st.stop()

if status_filter == "Pendientes":
    df = df[df["done"] == False]
elif status_filter == "Completadas":
    df = df[df["done"] == True]

if category_filter:
    df = df[df["category"].isin(category_filter)]

total = len(st.session_state.tasks)
done_count = sum(t["done"] for t in st.session_state.tasks)
pending_count = total - done_count
progress = int((done_count / total) * 100) if total else 0

c1, c2, c3, c4 = st.columns(4)
c1.markdown(f"<div class='metric-box'><b>Total</b><br><h3>{total}</h3></div>", unsafe_allow_html=True)
c2.markdown(f"<div class='metric-box'><b>Pendientes</b><br><h3>{pending_count}</h3></div>", unsafe_allow_html=True)
c3.markdown(f"<div class='metric-box'><b>Completadas</b><br><h3>{done_count}</h3></div>", unsafe_allow_html=True)
c4.markdown(f"<div class='metric-box'><b>Progreso</b><br><h3>{progress}%</h3></div>", unsafe_allow_html=True)

st.progress(progress / 100)
st.subheader("Tareas")

if df.empty:
    empty_state("Sin coincidencias", "No hay tareas para esos filtros.", "Ajusta filtros o crea una tarea nueva.")
else:
    for _, task in df.sort_values(["done", "due_date"]).iterrows():
        color = {"Alta": "#ef4444", "Media": "#f59e0b", "Baja": "#10b981"}.get(task["priority"], "#3b82f6")
        col_a, col_b, col_c = st.columns([7, 1.4, 1.4])
        with col_a:
            st.markdown(
                f"""
                <div class='task-card' style='border-left-color:{color}'>
                    <b>{'✅ ' if task['done'] else ''}{task['title']}</b><br>
                    <span class='small'>#{task['id']} | {task['category']} | Prioridad {task['priority']} | Fecha {task['due_date']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_b:
            if st.button("Hecha" if not task["done"] else "Deshacer", key=f"toggle_{task['id']}", use_container_width=True):
                for item in st.session_state.tasks:
                    if item["id"] == task["id"]:
                        item["done"] = not item["done"]
                        break
                st.rerun()
        with col_c:
            if st.button("Borrar", key=f"delete_{task['id']}", use_container_width=True):
                st.session_state.tasks = [t for t in st.session_state.tasks if t["id"] != task["id"]]
                st.rerun()

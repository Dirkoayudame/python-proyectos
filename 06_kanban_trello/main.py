from __future__ import annotations

import datetime as dt
import os
import sqlite3
from pathlib import Path

import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="Kanban Tipo Trello", page_icon="📌", layout="wide")

apply_theme()

DB_PATH = Path(__file__).with_name("kanban.db")
ADMIN_PIN = os.getenv("KANBAN_ADMIN_PIN", "1234")
COLUMNS = ["To Do", "Doing", "Done"]
PRIORITIES = ["Alta", "Media", "Baja"]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                owner TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'Media',
                status TEXT NOT NULL DEFAULT 'To Do',
                due_date TEXT,
                position INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def seed_cards() -> None:
    conn = get_conn()
    try:
        n = conn.execute("SELECT COUNT(*) AS n FROM cards").fetchone()["n"]
        if n > 0:
            return

        now = dt.datetime.utcnow().isoformat()
        initial = [
            ("Definir alcance", "Documentar MVP del tablero", "Ana", "Alta", "To Do", (dt.date.today() + dt.timedelta(days=2)).isoformat(), 1, now, now),
            ("Diseñar UI", "Crear layout de columnas y cards", "Luis", "Media", "Doing", (dt.date.today() + dt.timedelta(days=4)).isoformat(), 1, now, now),
            ("Publicar demo", "Subir version inicial", "Ana", "Baja", "Done", None, 1, now, now),
        ]
        conn.executemany(
            """
            INSERT INTO cards (title, description, owner, priority, status, due_date, position, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            initial,
        )
        conn.commit()
    finally:
        conn.close()


def list_cards() -> list[sqlite3.Row]:
    conn = get_conn()
    try:
        rows = conn.execute(
            """
            SELECT id, title, description, owner, priority, status, due_date, position, created_at, updated_at
            FROM cards
            ORDER BY
                CASE status
                    WHEN 'To Do' THEN 1
                    WHEN 'Doing' THEN 2
                    WHEN 'Done' THEN 3
                    ELSE 4
                END,
                position ASC,
                id DESC
            """
        ).fetchall()
        return rows
    finally:
        conn.close()


def next_position(status: str) -> int:
    conn = get_conn()
    try:
        row = conn.execute("SELECT COALESCE(MAX(position), 0) AS pos FROM cards WHERE status = ?", (status,)).fetchone()
        return int(row["pos"]) + 1
    finally:
        conn.close()


def create_card(title: str, description: str, owner: str, priority: str, status: str, due_date: str | None) -> None:
    conn = get_conn()
    try:
        now = dt.datetime.utcnow().isoformat()
        conn.execute(
            """
            INSERT INTO cards (title, description, owner, priority, status, due_date, position, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (title.strip(), description.strip(), owner.strip(), priority, status, due_date, next_position(status), now, now),
        )
        conn.commit()
    finally:
        conn.close()


def update_card(card_id: int, title: str, description: str, owner: str, priority: str, status: str, due_date: str | None) -> None:
    conn = get_conn()
    try:
        current = conn.execute("SELECT status FROM cards WHERE id = ?", (card_id,)).fetchone()
        if not current:
            return

        pos = next_position(status) if current["status"] != status else None
        now = dt.datetime.utcnow().isoformat()

        if pos is None:
            conn.execute(
                """
                UPDATE cards
                SET title = ?, description = ?, owner = ?, priority = ?, status = ?, due_date = ?, updated_at = ?
                WHERE id = ?
                """,
                (title.strip(), description.strip(), owner.strip(), priority, status, due_date, now, card_id),
            )
        else:
            conn.execute(
                """
                UPDATE cards
                SET title = ?, description = ?, owner = ?, priority = ?, status = ?, due_date = ?, position = ?, updated_at = ?
                WHERE id = ?
                """,
                (title.strip(), description.strip(), owner.strip(), priority, status, due_date, pos, now, card_id),
            )
        conn.commit()
    finally:
        conn.close()


def move_card(card_id: int, direction: str) -> None:
    conn = get_conn()
    try:
        row = conn.execute("SELECT status FROM cards WHERE id = ?", (card_id,)).fetchone()
        if not row:
            return

        current_idx = COLUMNS.index(row["status"])
        if direction == "left" and current_idx > 0:
            target = COLUMNS[current_idx - 1]
        elif direction == "right" and current_idx < len(COLUMNS) - 1:
            target = COLUMNS[current_idx + 1]
        else:
            return

        conn.execute(
            "UPDATE cards SET status = ?, position = ?, updated_at = ? WHERE id = ?",
            (target, next_position(target), dt.datetime.utcnow().isoformat(), card_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_card(card_id: int) -> None:
    conn = get_conn()
    try:
        conn.execute("DELETE FROM cards WHERE id = ?", (card_id,))
        conn.commit()
    finally:
        conn.close()


init_db()
seed_cards()

if "admin_ok" not in st.session_state:
    st.session_state.admin_ok = False

st.markdown(
    """
    <style>
      .main {background: var(--background-color);} 
      .card {
        border: 1px solid color-mix(in srgb, var(--text-color) 16%, transparent);
        border-radius: 14px;
        background: var(--secondary-background-color);
        color: var(--text-color);
        padding: 12px;
        margin-bottom: 10px;
      }
      .small {color: var(--text-color); opacity: 0.75; font-size: 0.88rem;}
      .stButton > button {white-space: nowrap;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Kanban Tipo Trello")
st.caption("Tablero funcional con persistencia SQLite")

with st.sidebar:
    st.subheader("Filtros")
    owner_filter = st.text_input("Responsable")
    priority_filter = st.selectbox("Prioridad", ["Todas"] + PRIORITIES)

    st.divider()
    st.subheader("Admin")
    if st.session_state.admin_ok:
        st.success("Admin activo")
        if st.button("Cerrar admin", width="stretch"):
            st.session_state.admin_ok = False
            st.rerun()
    else:
        pin = st.text_input("PIN admin", type="password")
        if st.button("Entrar admin", width="stretch"):
            if pin == ADMIN_PIN:
                st.session_state.admin_ok = True
                st.rerun()
            else:
                st.error("PIN incorrecto")

st.markdown("### Nueva tarjeta")
with st.form("new_card", clear_on_submit=True):
    title = st.text_input("Titulo")
    description = st.text_area("Descripcion")
    c1, c2 = st.columns(2)
    owner = c1.text_input("Responsable")
    priority = c2.selectbox("Prioridad", PRIORITIES, index=1)
    status = st.selectbox("Columna", COLUMNS)
    use_due = st.checkbox("Agregar fecha limite")
    due = st.date_input("Fecha limite", value=dt.date.today() + dt.timedelta(days=3), disabled=not use_due)
    submit = st.form_submit_button("Crear tarjeta", width="stretch")

if submit:
    if not title.strip():
        st.error("El titulo es obligatorio")
    else:
        create_card(title, description, owner, priority, status, due.isoformat() if use_due else None)
        st.success("Tarjeta creada")
        st.rerun()

cards = list_cards()

if owner_filter.strip():
    cards = [c for c in cards if owner_filter.strip().lower() in c["owner"].lower()]
if priority_filter != "Todas":
    cards = [c for c in cards if c["priority"] == priority_filter]

counts = {col: sum(1 for c in cards if c["status"] == col) for col in COLUMNS}
m1, m2, m3 = st.columns(3)
m1.metric("To Do", counts["To Do"])
m2.metric("Doing", counts["Doing"])
m3.metric("Done", counts["Done"])

columns_ui = st.columns(3)
for i, status in enumerate(COLUMNS):
    with columns_ui[i]:
        st.markdown(f"### {status}")
        subset = [c for c in cards if c["status"] == status]
        if not subset:
            empty_state("Sin tarjetas", "Esta columna no tiene tarjetas.", "Crea una nueva o mueve una desde otra columna.")
            continue

        for card in subset:
            color = {"Alta": "#ef4444", "Media": "#f59e0b", "Baja": "#10b981"}.get(card["priority"], "#3b82f6")
            st.markdown(
                f"""
                <div class='card' style='border-left: 6px solid {color};'>
                    <b>{card['title']}</b><br>
                    <span class='small'>{card['description'] or 'Sin descripcion'}</span><br>
                    <span class='small'>Responsable: {card['owner'] or 'N/D'}</span><br>
                    <span class='small'>Prioridad: {card['priority']} | Fecha: {card['due_date'] or 'Sin fecha'}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            a, b = st.columns(2)
            with a:
                if st.button("Izq", key=f"left_{card['id']}", width="stretch"):
                    move_card(card["id"], "left")
                    st.rerun()
            with b:
                if st.button("Der", key=f"right_{card['id']}", width="stretch"):
                    move_card(card["id"], "right")
                    st.rerun()

            if st.button("Borrar", key=f"del_{card['id']}", width="stretch"):
                delete_card(card["id"])
                st.rerun()

            with st.form(f"edit_{card['id']}"):
                st.caption("Editar tarjeta")
                e_title = st.text_input("Titulo", value=card["title"], key=f"t_{card['id']}")
                e_desc = st.text_area("Descripcion", value=card["description"], key=f"d_{card['id']}")
                e1, e2 = st.columns(2)
                e_owner = e1.text_input("Responsable", value=card["owner"], key=f"o_{card['id']}")
                e_priority = e2.selectbox(
                    "Prioridad",
                    PRIORITIES,
                    index=PRIORITIES.index(card["priority"]),
                    key=f"p_{card['id']}",
                )
                e_status = st.selectbox(
                    "Columna",
                    COLUMNS,
                    index=COLUMNS.index(card["status"]),
                    key=f"s_{card['id']}",
                )

                clear_due = st.checkbox("Quitar fecha", value=card["due_date"] is None, key=f"clear_{card['id']}")
                due_val = dt.date.today() + dt.timedelta(days=3)
                if card["due_date"]:
                    due_val = dt.date.fromisoformat(card["due_date"])
                e_due = st.date_input("Fecha limite", value=due_val, disabled=clear_due, key=f"due_{card['id']}")

                update = st.form_submit_button("Guardar cambios", width="stretch")

            if update:
                if not e_title.strip():
                    st.error("El titulo es obligatorio")
                else:
                    update_card(
                        card_id=card["id"],
                        title=e_title,
                        description=e_desc,
                        owner=e_owner,
                        priority=e_priority,
                        status=e_status,
                        due_date=None if clear_due else e_due.isoformat(),
                    )
                    st.success("Tarjeta actualizada")
                    st.rerun()

st.divider()
st.markdown("### Controles admin")
if st.session_state.admin_ok:
    if st.button("Reiniciar tablero de ejemplo", width="stretch"):
        conn = get_conn()
        try:
            conn.execute("DELETE FROM cards")
            conn.commit()
        finally:
            conn.close()
        seed_cards()
        st.success("Tablero reiniciado")
        st.rerun()
else:
    empty_state("Admin desactivado", "Los controles de mantenimiento requieren permisos admin.", "Activa admin desde la barra lateral.")

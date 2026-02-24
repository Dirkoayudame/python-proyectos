from __future__ import annotations

import datetime as dt
import os
import sqlite3
from pathlib import Path

import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="Sistema de Reservas", page_icon="📅", layout="wide")

apply_theme()

DB_PATH = Path(__file__).with_name("reservas.db")
ADMIN_PIN = os.getenv("RESERVAS_ADMIN_PIN", "1234")

SLOT_LABELS = [
    "09:00",
    "09:30",
    "10:00",
    "10:30",
    "11:00",
    "11:30",
    "12:00",
    "12:30",
    "16:00",
    "16:30",
    "17:00",
    "17:30",
    "18:00",
    "18:30",
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                allow_weekends INTEGER NOT NULL DEFAULT 0,
                max_days_ahead INTEGER NOT NULL DEFAULT 30
            );

            CREATE TABLE IF NOT EXISTS blocked_slots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                slot TEXT NOT NULL,
                reason TEXT,
                created_at TEXT NOT NULL,
                UNIQUE(date, slot)
            );

            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                email TEXT NOT NULL,
                service TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
                date TEXT NOT NULL,
                slot TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Confirmada',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(date, slot)
            );
            """
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO settings (id, allow_weekends, max_days_ahead)
            VALUES (1, 0, 30)
            """
        )
        conn.commit()
    finally:
        conn.close()


def get_settings() -> sqlite3.Row:
    conn = get_conn()
    try:
        row = conn.execute("SELECT allow_weekends, max_days_ahead FROM settings WHERE id = 1").fetchone()
        return row
    finally:
        conn.close()


def update_settings(allow_weekends: bool, max_days_ahead: int) -> None:
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE settings SET allow_weekends = ?, max_days_ahead = ? WHERE id = 1",
            (1 if allow_weekends else 0, max_days_ahead),
        )
        conn.commit()
    finally:
        conn.close()


def list_reservations(limit: int = 200) -> list[sqlite3.Row]:
    conn = get_conn()
    try:
        rows = conn.execute(
            """
            SELECT id, customer_name, email, service, notes, date, slot, status, created_at, updated_at
            FROM reservations
            ORDER BY date ASC, slot ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return rows
    finally:
        conn.close()


def reserved_slots(date_iso: str) -> set[str]:
    conn = get_conn()
    try:
        res = conn.execute(
            "SELECT slot FROM reservations WHERE date = ? AND status != 'Cancelada'",
            (date_iso,),
        ).fetchall()
        blocked = conn.execute("SELECT slot FROM blocked_slots WHERE date = ?", (date_iso,)).fetchall()
        return {r["slot"] for r in res} | {b["slot"] for b in blocked}
    finally:
        conn.close()


def create_reservation(name: str, email: str, service: str, notes: str, date_iso: str, slot: str) -> tuple[bool, str]:
    conn = get_conn()
    try:
        conn.execute("BEGIN IMMEDIATE")

        in_use = conn.execute(
            "SELECT id FROM reservations WHERE date = ? AND slot = ? AND status != 'Cancelada'",
            (date_iso, slot),
        ).fetchone()
        blocked = conn.execute(
            "SELECT id FROM blocked_slots WHERE date = ? AND slot = ?",
            (date_iso, slot),
        ).fetchone()
        if in_use or blocked:
            conn.rollback()
            return False, "Ese horario ya no esta disponible."

        now = dt.datetime.utcnow().isoformat()
        conn.execute(
            """
            INSERT INTO reservations (customer_name, email, service, notes, date, slot, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, 'Confirmada', ?, ?)
            """,
            (name.strip(), email.strip(), service.strip(), notes.strip(), date_iso, slot, now, now),
        )
        conn.commit()
        return True, "Reserva confirmada"
    except sqlite3.IntegrityError:
        conn.rollback()
        return False, "Ese horario ya no esta disponible."
    finally:
        conn.close()


def cancel_reservation(reservation_id: int) -> None:
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE reservations SET status = 'Cancelada', updated_at = ? WHERE id = ?",
            (dt.datetime.utcnow().isoformat(), reservation_id),
        )
        conn.commit()
    finally:
        conn.close()


def update_reservation_status(reservation_id: int, status: str) -> None:
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE reservations SET status = ?, updated_at = ? WHERE id = ?",
            (status, dt.datetime.utcnow().isoformat(), reservation_id),
        )
        conn.commit()
    finally:
        conn.close()


def block_slot(date_iso: str, slot: str, reason: str) -> tuple[bool, str]:
    conn = get_conn()
    try:
        exists = conn.execute(
            "SELECT id FROM reservations WHERE date = ? AND slot = ? AND status != 'Cancelada'",
            (date_iso, slot),
        ).fetchone()
        if exists:
            return False, "No puedes bloquear: el horario ya tiene reserva activa."

        conn.execute(
            "INSERT INTO blocked_slots (date, slot, reason, created_at) VALUES (?, ?, ?, ?)",
            (date_iso, slot, reason.strip(), dt.datetime.utcnow().isoformat()),
        )
        conn.commit()
        return True, "Horario bloqueado"
    except sqlite3.IntegrityError:
        return False, "Ese horario ya estaba bloqueado."
    finally:
        conn.close()


def unblock_slot(date_iso: str, slot: str) -> None:
    conn = get_conn()
    try:
        conn.execute("DELETE FROM blocked_slots WHERE date = ? AND slot = ?", (date_iso, slot))
        conn.commit()
    finally:
        conn.close()


def list_blocked_slots(limit: int = 200) -> list[sqlite3.Row]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT id, date, slot, reason, created_at FROM blocked_slots ORDER BY date ASC, slot ASC LIMIT ?",
            (limit,),
        ).fetchall()
        return rows
    finally:
        conn.close()


def valid_booking_day(day: dt.date, allow_weekends: bool) -> bool:
    if allow_weekends:
        return True
    return day.weekday() < 5


init_db()
if "admin_ok" not in st.session_state:
    st.session_state.admin_ok = False

settings = get_settings()
allow_weekends = bool(settings["allow_weekends"])
max_days_ahead = int(settings["max_days_ahead"])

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
      .muted {color: var(--text-color); opacity: 0.75; font-size: 0.9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Sistema de Reservas")
st.caption("Agenda de citas con disponibilidad, cancelaciones y panel admin")

with st.sidebar:
    st.subheader("Modo admin")
    if st.session_state.admin_ok:
        st.success("Admin activo")
        if st.button("Cerrar admin", width="stretch"):
            st.session_state.admin_ok = False
            st.rerun()
    else:
        pin = st.text_input("PIN", type="password")
        if st.button("Entrar", width="stretch"):
            if pin == ADMIN_PIN:
                st.session_state.admin_ok = True
                st.rerun()
            else:
                st.error("PIN incorrecto")


book_tab, my_tab, admin_tab = st.tabs(["Reservar", "Agenda", "Admin"])

with book_tab:
    st.markdown("### Nueva reserva")

    min_date = dt.date.today()
    max_date = min_date + dt.timedelta(days=max_days_ahead)

    with st.form("reserve_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name = c1.text_input("Nombre")
        email = c2.text_input("Email")

        c3, c4 = st.columns(2)
        service = c3.selectbox("Servicio", ["Consulta", "Asesoria", "Seguimiento", "Otro"])
        date_value = c4.date_input("Fecha", value=min_date, min_value=min_date, max_value=max_date)

        notes = st.text_area("Notas (opcional)")

        if not valid_booking_day(date_value, allow_weekends):
            st.warning("Ese dia no esta disponible por configuracion (fin de semana deshabilitado).")

        date_iso = date_value.isoformat()
        taken = reserved_slots(date_iso)
        available_slots = [slot for slot in SLOT_LABELS if slot not in taken]

        slot = st.selectbox("Horario", available_slots if available_slots else ["Sin espacios"], disabled=not available_slots)
        submit_booking = st.form_submit_button("Confirmar reserva", width="stretch", disabled=not available_slots)

    if submit_booking:
        if not name.strip() or not email.strip():
            st.error("Nombre y email son obligatorios")
        elif not valid_booking_day(date_value, allow_weekends):
            st.error("No se permiten reservas en fin de semana")
        else:
            ok, msg = create_reservation(name, email, service, notes, date_iso, slot)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

with my_tab:
    st.markdown("### Agenda general")
    items = list_reservations()
    if not items:
        empty_state("Sin reservas", "Todavia no hay reservas registradas.", "Crea una nueva reserva desde la pestaña Reservar.")
    else:
        status_filter = st.selectbox("Estado", ["Todos", "Confirmada", "Atendida", "Cancelada"])
        if status_filter != "Todos":
            items = [i for i in items if i["status"] == status_filter]

        for r in items:
            st.markdown(
                f"""
                <div class='card'>
                  <b>#{r['id']} - {r['customer_name']}</b><br>
                  <span class='muted'>{r['email']} | {r['service']}</span><br>
                  Fecha: {r['date']} - {r['slot']}<br>
                  Estado: <b>{r['status']}</b><br>
                  <span class='muted'>{r['notes'] or 'Sin notas'}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if r["status"] != "Cancelada":
                if st.button("Cancelar", key=f"cancel_{r['id']}", width="stretch"):
                    cancel_reservation(r["id"])
                    st.success("Reserva cancelada")
                    st.rerun()

with admin_tab:
    st.markdown("### Panel admin")
    if not st.session_state.admin_ok:
        empty_state("Modo admin bloqueado", "Se requiere PIN para administrar configuracion y horarios.", "Activa modo admin desde la barra lateral.")
    else:
        st.markdown("#### Configuracion")
        with st.form("settings_form"):
            cfg_allow_weekends = st.checkbox("Permitir reservas en fin de semana", value=allow_weekends)
            cfg_max_days = st.slider("Dias maximos para reservar", min_value=7, max_value=120, value=max_days_ahead)
            save_cfg = st.form_submit_button("Guardar configuracion", width="stretch")

        if save_cfg:
            update_settings(cfg_allow_weekends, cfg_max_days)
            st.success("Configuracion guardada")
            st.rerun()

        st.divider()
        st.markdown("#### Gestion de horarios bloqueados")
        b1, b2, b3 = st.columns(3)
        block_date = b1.date_input("Fecha a bloquear", value=dt.date.today() + dt.timedelta(days=1), key="block_date")
        block_slot_val = b2.selectbox("Horario", SLOT_LABELS, key="block_slot")
        block_reason = b3.text_input("Motivo", key="block_reason")
        if st.button("Bloquear horario", width="stretch"):
            ok, msg = block_slot(block_date.isoformat(), block_slot_val, block_reason)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

        blocked = list_blocked_slots()
        if blocked:
            st.markdown("#### Horarios bloqueados")
            for item in blocked:
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"- {item['date']} {item['slot']} ({item['reason'] or 'Sin motivo'})")
                if c2.button("Quitar", key=f"unblock_{item['id']}", width="stretch"):
                    unblock_slot(item["date"], item["slot"])
                    st.rerun()

        st.divider()
        st.markdown("#### Cambiar estado de reservas")
        for r in list_reservations():
            if r["status"] == "Cancelada":
                continue
            row1, row2 = st.columns([3, 2])
            row1.write(f"#{r['id']} {r['customer_name']} | {r['date']} {r['slot']} | {r['status']}")
            new_status = row2.selectbox(
                "Nuevo estado",
                ["Confirmada", "Atendida", "Cancelada"],
                index=["Confirmada", "Atendida", "Cancelada"].index(r["status"]),
                key=f"status_sel_{r['id']}",
            )
            if st.button("Actualizar estado", key=f"status_btn_{r['id']}", width="stretch"):
                update_reservation_status(r["id"], new_status)
                st.rerun()

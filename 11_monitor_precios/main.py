from __future__ import annotations

import datetime as dt
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="Monitor de Precios", page_icon="💲", layout="wide")

apply_theme()

DB_PATH = Path(__file__).with_name("precios.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                url TEXT NOT NULL DEFAULT '',
                target_price REAL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                price REAL NOT NULL,
                source TEXT NOT NULL DEFAULT 'manual',
                created_at TEXT NOT NULL,
                FOREIGN KEY(product_id) REFERENCES products(id)
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def add_product(name: str, url: str, target_price: float | None) -> None:
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO products (name, url, target_price, created_at) VALUES (?, ?, ?, ?)",
            (name.strip(), url.strip(), target_price, dt.datetime.utcnow().isoformat()),
        )
        conn.commit()
    finally:
        conn.close()


def list_products() -> list[sqlite3.Row]:
    conn = get_conn()
    try:
        return conn.execute("SELECT id, name, url, target_price, created_at FROM products ORDER BY id DESC").fetchall()
    finally:
        conn.close()


def add_price(product_id: int, price: float, source: str = "manual") -> None:
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO price_history (product_id, price, source, created_at) VALUES (?, ?, ?, ?)",
            (product_id, price, source, dt.datetime.utcnow().isoformat()),
        )
        conn.commit()
    finally:
        conn.close()


def latest_prices_df() -> pd.DataFrame:
    conn = get_conn()
    try:
        query = """
        SELECT p.id AS product_id, p.name, p.url, p.target_price, h.price AS current_price, h.created_at
        FROM products p
        LEFT JOIN price_history h
          ON h.id = (
              SELECT h2.id
              FROM price_history h2
              WHERE h2.product_id = p.id
              ORDER BY h2.created_at DESC
              LIMIT 1
          )
        ORDER BY p.id DESC
        """
        rows = conn.execute(query).fetchall()
        return pd.DataFrame([dict(r) for r in rows])
    finally:
        conn.close()


def history_df() -> pd.DataFrame:
    conn = get_conn()
    try:
        rows = conn.execute(
            """
            SELECT p.name, h.product_id, h.price, h.source, h.created_at
            FROM price_history h
            JOIN products p ON p.id = h.product_id
            ORDER BY h.created_at ASC
            """
        ).fetchall()
        return pd.DataFrame([dict(r) for r in rows])
    finally:
        conn.close()


init_db()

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
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Monitor de Precios")
st.caption("Seguimiento de precios, historico y alertas por objetivo")

add_tab, track_tab = st.tabs(["Productos", "Seguimiento"])

with add_tab:
    st.markdown("### Agregar producto")
    with st.form("add_product", clear_on_submit=True):
        n1, n2 = st.columns(2)
        name = n1.text_input("Nombre")
        url = n2.text_input("URL (opcional)")
        target = st.number_input("Precio objetivo (0 = sin objetivo)", min_value=0.0, value=0.0, step=10.0)
        save = st.form_submit_button("Guardar", width="stretch")

    if save:
        if not name.strip():
            st.error("Nombre obligatorio")
        else:
            add_product(name, url, target if target > 0 else None)
            st.success("Producto agregado")
            st.rerun()

    st.markdown("### Registrar precio manual")
    products = list_products()
    if not products:
        empty_state("Sin productos", "Aun no hay productos registrados.", "Agrega productos en la pestaña Productos.")
    else:
        p_map = {f"#{p['id']} - {p['name']}": p for p in products}
        sel = st.selectbox("Producto", list(p_map.keys()))
        price = st.number_input("Precio actual", min_value=0.01, value=100.0, step=1.0)
        if st.button("Guardar precio", width="stretch"):
            add_price(p_map[sel]["id"], float(price), source="manual")
            st.success("Precio registrado")
            st.rerun()

with track_tab:
    latest = latest_prices_df()
    hist = history_df()

    if latest.empty:
        empty_state("Sin monitoreo", "No hay precios suficientes para monitorear.", "Registra al menos un precio manual por producto.")
        st.stop()

    alerts = latest[
        latest["target_price"].notna()
        & latest["current_price"].notna()
        & (latest["current_price"] <= latest["target_price"])
    ]

    c1, c2, c3 = st.columns(3)
    c1.metric("Productos", int(len(latest)))
    c2.metric("Con precio", int(latest["current_price"].notna().sum()))
    c3.metric("Alertas activas", int(len(alerts)))

    if not alerts.empty:
        st.warning("Hay productos por debajo o igual a su precio objetivo.")
        st.dataframe(alerts[["name", "current_price", "target_price", "created_at"]], width="stretch", hide_index=True)

    view = latest.copy()
    view["delta_objetivo"] = view["current_price"] - view["target_price"]
    st.markdown("### Ultimo precio por producto")
    st.dataframe(view, width="stretch", hide_index=True)

    if not hist.empty:
        st.markdown("### Tendencia de precios")
        hist["created_at"] = pd.to_datetime(hist["created_at"], errors="coerce")
        fig = px.line(hist, x="created_at", y="price", color="name", markers=True, title="Historico de precios")
        st.plotly_chart(fig, width="stretch")

        csv_out = hist.to_csv(index=False).encode("utf-8")
        st.download_button("Descargar historico CSV", csv_out, "historico_precios.csv", "text/csv", width="stretch")

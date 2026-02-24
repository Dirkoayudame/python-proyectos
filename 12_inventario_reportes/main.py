from __future__ import annotations

import datetime as dt
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="Inventario + Reportes", page_icon="📦", layout="wide")

apply_theme()

DB_PATH = Path(__file__).with_name("inventario.db")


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
                sku TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                stock INTEGER NOT NULL,
                min_stock INTEGER NOT NULL,
                cost REAL NOT NULL,
                price REAL NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                movement_type TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                FOREIGN KEY(product_id) REFERENCES products(id)
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def list_products() -> pd.DataFrame:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT id, sku, name, category, stock, min_stock, cost, price, created_at, updated_at FROM products ORDER BY id DESC"
        ).fetchall()
        return pd.DataFrame([dict(r) for r in rows])
    finally:
        conn.close()


def list_movements(limit: int = 500) -> pd.DataFrame:
    conn = get_conn()
    try:
        rows = conn.execute(
            """
            SELECT m.id, p.sku, p.name, m.movement_type, m.quantity, m.note, m.created_at
            FROM movements m
            JOIN products p ON p.id = m.product_id
            ORDER BY m.created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return pd.DataFrame([dict(r) for r in rows])
    finally:
        conn.close()


def add_product(sku: str, name: str, category: str, stock: int, min_stock: int, cost: float, price: float) -> tuple[bool, str]:
    conn = get_conn()
    try:
        now = dt.datetime.utcnow().isoformat()
        conn.execute(
            """
            INSERT INTO products (sku, name, category, stock, min_stock, cost, price, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (sku.strip(), name.strip(), category.strip(), stock, min_stock, cost, price, now, now),
        )
        conn.commit()
        return True, "Producto agregado"
    except sqlite3.IntegrityError:
        return False, "SKU duplicado"
    finally:
        conn.close()


def adjust_stock(product_id: int, movement_type: str, quantity: int, note: str) -> tuple[bool, str]:
    conn = get_conn()
    try:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT stock FROM products WHERE id = ?", (product_id,)).fetchone()
        if not row:
            conn.rollback()
            return False, "Producto no encontrado"

        current_stock = int(row["stock"])
        new_stock = current_stock + quantity if movement_type == "Entrada" else current_stock - quantity

        if new_stock < 0:
            conn.rollback()
            return False, "Stock insuficiente"

        now = dt.datetime.utcnow().isoformat()
        conn.execute("UPDATE products SET stock = ?, updated_at = ? WHERE id = ?", (new_stock, now, product_id))
        conn.execute(
            "INSERT INTO movements (product_id, movement_type, quantity, note, created_at) VALUES (?, ?, ?, ?, ?)",
            (product_id, movement_type, quantity, note.strip(), now),
        )
        conn.commit()
        return True, "Movimiento aplicado"
    finally:
        conn.close()


def seed_if_empty() -> None:
    if not list_products().empty:
        return

    add_product("SKU-1001", "Teclado", "Computo", 10, 4, 450, 799)
    add_product("SKU-1002", "Mouse", "Computo", 18, 6, 180, 349)
    add_product("SKU-1003", "Webcam", "Accesorios", 5, 3, 350, 699)


init_db()
seed_if_empty()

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

st.title("Inventario + Reportes")
st.caption("Control de stock, movimientos y exportables CSV")

products_tab, moves_tab, reports_tab = st.tabs(["Inventario", "Movimientos", "Reportes"])

with products_tab:
    st.markdown("### Nuevo producto")
    with st.form("new_product", clear_on_submit=True):
        a, b, c = st.columns(3)
        sku = a.text_input("SKU")
        name = b.text_input("Nombre")
        category = c.text_input("Categoria", value="General")
        d, e, f, g = st.columns(4)
        stock = d.number_input("Stock inicial", min_value=0, value=0)
        min_stock = e.number_input("Stock minimo", min_value=0, value=0)
        cost = f.number_input("Costo", min_value=0.0, value=1.0)
        price = g.number_input("Precio venta", min_value=0.0, value=1.0)
        save = st.form_submit_button("Agregar producto", width="stretch")

    if save:
        if not sku.strip() or not name.strip():
            st.error("SKU y nombre son obligatorios")
        else:
            ok, msg = add_product(sku, name, category, int(stock), int(min_stock), float(cost), float(price))
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    df_prod = list_products()
    if df_prod.empty:
        empty_state("Sin inventario", "No hay productos cargados.", "Agrega un producto para comenzar.")
    else:
        st.markdown("### Stock actual")
        low = df_prod[df_prod["stock"] <= df_prod["min_stock"]]
        if not low.empty:
            st.warning(f"Productos en alerta de stock minimo: {len(low)}")

        st.dataframe(df_prod, width="stretch", hide_index=True)

with moves_tab:
    df_prod = list_products()
    if df_prod.empty:
        empty_state("Inventario requerido", "Necesitas productos para registrar movimientos.", "Crea productos en la pestaña Inventario.")
    else:
        st.markdown("### Registrar movimiento")
        label_map = {f"{r['sku']} - {r['name']} (stock {r['stock']})": int(r["id"]) for _, r in df_prod.iterrows()}
        selected = st.selectbox("Producto", list(label_map.keys()))
        m1, m2, m3 = st.columns(3)
        movement_type = m1.selectbox("Tipo", ["Entrada", "Salida"])
        quantity = m2.number_input("Cantidad", min_value=1, value=1)
        note = m3.text_input("Nota")
        if st.button("Aplicar movimiento", width="stretch"):
            ok, msg = adjust_stock(label_map[selected], movement_type, int(quantity), note)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

        st.markdown("### Historial")
        df_mov = list_movements(limit=300)
        st.dataframe(df_mov, width="stretch", hide_index=True)

with reports_tab:
    df_prod = list_products()
    df_mov = list_movements(limit=500)

    if df_prod.empty:
        empty_state("Sin datos", "No hay datos para generar reportes.", "Carga inventario y movimientos para ver KPIs.")
        st.stop()

    inventory_value = float((df_prod["stock"] * df_prod["cost"]).sum())
    sales_value = float((df_prod["stock"] * df_prod["price"]).sum())

    c1, c2, c3 = st.columns(3)
    c1.metric("Productos", int(len(df_prod)))
    c2.metric("Valor inventario (costo)", f"${inventory_value:,.2f}")
    c3.metric("Valor potencial venta", f"${sales_value:,.2f}")

    by_category = df_prod.groupby("category", as_index=False)["stock"].sum().sort_values("stock", ascending=False)
    fig = px.bar(by_category, x="category", y="stock", title="Unidades por categoria", text_auto=True)
    st.plotly_chart(fig, width="stretch")

    st.download_button(
        "Descargar inventario CSV",
        data=df_prod.to_csv(index=False).encode("utf-8"),
        file_name="inventario.csv",
        mime="text/csv",
        width="stretch",
    )

    if not df_mov.empty:
        st.download_button(
            "Descargar movimientos CSV",
            data=df_mov.to_csv(index=False).encode("utf-8"),
            file_name="movimientos.csv",
            mime="text/csv",
            width="stretch",
        )

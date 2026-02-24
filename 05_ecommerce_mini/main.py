from __future__ import annotations

import datetime as dt
import os
import sqlite3
from pathlib import Path

import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="E-commerce Mini", page_icon="🛒", layout="wide")

apply_theme()

DB_PATH = Path(__file__).with_name("ecommerce.db")
ADMIN_PIN = os.getenv("ECOM_ADMIN_PIN", "1234")


# ---------- DB ----------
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
                category TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL,
                image_url TEXT,
                active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                email TEXT NOT NULL,
                address TEXT NOT NULL,
                total REAL NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                unit_price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY(order_id) REFERENCES orders(id)
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def seed_products() -> None:
    conn = get_conn()
    try:
        count = conn.execute("SELECT COUNT(*) AS n FROM products").fetchone()["n"]
        if count > 0:
            return

        now = dt.datetime.utcnow().isoformat()
        data = [
            ("Audifonos Pro", "Audio", 1299.0, 12, "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=1200", 1, now),
            ("Teclado Mecanico", "Computo", 1799.0, 8, "https://images.unsplash.com/photo-1517336714739-489689fd1ca8?w=1200", 1, now),
            ("Mouse Inalambrico", "Computo", 699.0, 20, "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=1200", 1, now),
            ("Camara Web HD", "Accesorios", 899.0, 10, "https://images.unsplash.com/photo-1587825140400-61f86a15f38a?w=1200", 1, now),
            ("Lampara Escritorio", "Hogar", 549.0, 15, "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?w=1200", 1, now),
            ("Bocina Bluetooth", "Audio", 999.0, 9, "https://images.unsplash.com/photo-1518444065439-e933c06ce9cd?w=1200", 1, now),
        ]
        conn.executemany(
            """
            INSERT INTO products (name, category, price, stock, image_url, active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            data,
        )
        conn.commit()
    finally:
        conn.close()


def fetch_products(active_only: bool = True) -> list[sqlite3.Row]:
    conn = get_conn()
    try:
        if active_only:
            rows = conn.execute(
                "SELECT id, name, category, price, stock, image_url, active FROM products WHERE active = 1 ORDER BY id DESC"
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, name, category, price, stock, image_url, active FROM products ORDER BY id DESC"
            ).fetchall()
        return rows
    finally:
        conn.close()


def create_product(name: str, category: str, price: float, stock: int, image_url: str) -> None:
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO products (name, category, price, stock, image_url, active, created_at) VALUES (?, ?, ?, ?, ?, 1, ?)",
            (name, category, price, stock, image_url.strip(), dt.datetime.utcnow().isoformat()),
        )
        conn.commit()
    finally:
        conn.close()


def update_product(product_id: int, price: float, stock: int, active: bool) -> None:
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE products SET price = ?, stock = ?, active = ? WHERE id = ?",
            (price, stock, 1 if active else 0, product_id),
        )
        conn.commit()
    finally:
        conn.close()


def create_order(customer_name: str, email: str, address: str, cart: dict[int, int]) -> tuple[bool, str]:
    conn = get_conn()
    try:
        conn.execute("BEGIN IMMEDIATE")
        product_ids = tuple(cart.keys())
        placeholders = ",".join(["?"] * len(product_ids))
        rows = conn.execute(
            f"SELECT id, name, price, stock, active FROM products WHERE id IN ({placeholders})",
            product_ids,
        ).fetchall()
        by_id = {row["id"]: row for row in rows}

        total = 0.0
        items: list[tuple[int, str, float, int, float]] = []
        for product_id, qty in cart.items():
            row = by_id.get(product_id)
            if not row or row["active"] != 1:
                conn.rollback()
                return False, "Uno de los productos ya no esta disponible."
            if row["stock"] < qty:
                conn.rollback()
                return False, f"Stock insuficiente para {row['name']}."

            subtotal = float(row["price"]) * qty
            total += subtotal
            items.append((product_id, row["name"], float(row["price"]), qty, subtotal))

        order_cursor = conn.execute(
            """
            INSERT INTO orders (customer_name, email, address, total, status, created_at)
            VALUES (?, ?, ?, ?, 'Confirmado', ?)
            """,
            (customer_name.strip(), email.strip(), address.strip(), total, dt.datetime.utcnow().isoformat()),
        )
        order_id = order_cursor.lastrowid

        for product_id, name, unit_price, qty, subtotal in items:
            conn.execute(
                """
                INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (order_id, product_id, name, unit_price, qty, subtotal),
            )
            conn.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (qty, product_id))

        conn.commit()
        return True, f"Orden #{order_id} creada por ${total:,.2f}"
    except Exception:
        conn.rollback()
        return False, "No se pudo completar el checkout."
    finally:
        conn.close()


def fetch_orders(limit: int = 20) -> list[sqlite3.Row]:
    conn = get_conn()
    try:
        rows = conn.execute(
            """
            SELECT id, customer_name, email, total, status, created_at
            FROM orders
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return rows
    finally:
        conn.close()


# ---------- State ----------
init_db()
seed_products()

if "cart" not in st.session_state:
    st.session_state.cart = {}
if "admin_ok" not in st.session_state:
    st.session_state.admin_ok = False


# ---------- UI ----------
st.markdown(
    """
    <style>
      .main {background: var(--background-color);} 
      .card {
        border: 1px solid color-mix(in srgb, var(--text-color) 16%, transparent);
        border-radius: 14px;
        padding: 12px;
        background: var(--secondary-background-color);
        color: var(--text-color);
      }
      .muted {color: var(--text-color); opacity: 0.75; font-size: 0.9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("E-commerce Mini")
st.caption("Catalogo, carrito, checkout simulado y panel admin con SQLite")

with st.sidebar:
    st.subheader("Carrito")
    total_items = sum(st.session_state.cart.values())
    st.metric("Items", total_items)

    if st.button("Vaciar carrito", width="stretch"):
        st.session_state.cart = {}
        st.rerun()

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


catalog_tab, cart_tab, admin_tab, orders_tab = st.tabs(["Tienda", "Carrito", "Admin", "Pedidos"])

with catalog_tab:
    products = fetch_products(active_only=True)
    categories = sorted({p["category"] for p in products})

    s1, s2 = st.columns([2, 1])
    search = s1.text_input("Buscar producto")
    selected_category = s2.selectbox("Categoria", ["Todas"] + categories)

    filtered = []
    for p in products:
        name_ok = search.strip().lower() in p["name"].lower() if search.strip() else True
        cat_ok = selected_category == "Todas" or p["category"] == selected_category
        if name_ok and cat_ok:
            filtered.append(p)

    if not filtered:
        empty_state("Sin productos", "No hay productos para este filtro.", "Ajusta busqueda/categoria o crea productos en Admin.")

    cols = st.columns(3)
    for idx, p in enumerate(filtered):
        with cols[idx % 3]:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            if p["image_url"]:
                st.image(p["image_url"], width="stretch")
            st.subheader(p["name"])
            st.markdown(f"<div class='muted'>{p['category']}</div>", unsafe_allow_html=True)
            st.write(f"**${p['price']:,.2f}**")
            st.write(f"Stock: {p['stock']}")

            qty = st.number_input(
                "Cantidad",
                min_value=1,
                max_value=max(int(p["stock"]), 1),
                value=1,
                key=f"qty_{p['id']}",
            )
            disabled_add = p["stock"] <= 0
            if st.button("Agregar", key=f"add_{p['id']}", width="stretch", disabled=disabled_add):
                current = st.session_state.cart.get(p["id"], 0)
                if current + int(qty) > int(p["stock"]):
                    st.warning("Supera el stock disponible")
                else:
                    st.session_state.cart[p["id"]] = current + int(qty)
                    st.success("Producto agregado")
            st.markdown("</div>", unsafe_allow_html=True)

with cart_tab:
    st.subheader("Resumen de compra")
    if not st.session_state.cart:
        empty_state("Carrito vacio", "Aun no agregaste productos.", "Ve a Tienda y agrega al menos un item.")
    else:
        rows = fetch_products(active_only=False)
        by_id = {r["id"]: r for r in rows}

        total = 0.0
        for product_id, qty in list(st.session_state.cart.items()):
            p = by_id.get(product_id)
            if not p:
                continue
            subtotal = float(p["price"]) * qty
            total += subtotal

            c1, c2, c3, c4 = st.columns([4, 1, 1.5, 1])
            c1.write(p["name"])
            c2.write(f"x{qty}")
            c3.write(f"${subtotal:,.2f}")
            if c4.button("Quitar", key=f"rm_{product_id}", width="stretch"):
                st.session_state.cart.pop(product_id, None)
                st.rerun()

        st.divider()
        st.write(f"### Total: ${total:,.2f}")

        with st.form("checkout_form"):
            st.markdown("#### Checkout")
            customer_name = st.text_input("Nombre")
            email = st.text_input("Email")
            address = st.text_area("Direccion")
            confirm = st.form_submit_button("Confirmar compra", width="stretch")

        if confirm:
            if not customer_name.strip() or not email.strip() or not address.strip():
                st.error("Completa todos los datos del checkout.")
            else:
                ok, message = create_order(customer_name, email, address, st.session_state.cart)
                if ok:
                    st.success(message)
                    st.session_state.cart = {}
                    st.rerun()
                else:
                    st.error(message)

with admin_tab:
    st.subheader("Panel admin")
    if not st.session_state.admin_ok:
        empty_state("Modo admin bloqueado", "Necesitas el PIN para administrar productos.", "Ingresa el PIN en la barra lateral.")
    else:
        with st.form("new_product_form", clear_on_submit=True):
            st.markdown("#### Nuevo producto")
            n1, n2 = st.columns(2)
            name = n1.text_input("Nombre")
            category = n2.text_input("Categoria", value="General")
            n3, n4 = st.columns(2)
            price = n3.number_input("Precio", min_value=1.0, value=100.0, step=10.0)
            stock = n4.number_input("Stock", min_value=0, value=5, step=1)
            image_url = st.text_input("URL imagen (opcional)")
            submit_product = st.form_submit_button("Guardar producto", width="stretch")

        if submit_product:
            if not name.strip() or not category.strip():
                st.error("Nombre y categoria son obligatorios")
            else:
                create_product(name.strip(), category.strip(), float(price), int(stock), image_url)
                st.success("Producto creado")
                st.rerun()

        st.markdown("#### Inventario")
        for p in fetch_products(active_only=False):
            with st.expander(f"#{p['id']} - {p['name']}"):
                e1, e2, e3 = st.columns(3)
                new_price = e1.number_input("Precio", min_value=1.0, value=float(p["price"]), key=f"price_{p['id']}")
                new_stock = e2.number_input("Stock", min_value=0, value=int(p["stock"]), step=1, key=f"stock_{p['id']}")
                new_active = e3.checkbox("Activo", value=bool(p["active"]), key=f"active_{p['id']}")
                if st.button("Actualizar", key=f"upd_{p['id']}", width="stretch"):
                    update_product(p["id"], float(new_price), int(new_stock), new_active)
                    st.success("Producto actualizado")
                    st.rerun()

with orders_tab:
    st.subheader("Ultimos pedidos")
    orders = fetch_orders(limit=30)
    if not orders:
        empty_state("Sin pedidos", "Aun no se registran pedidos.", "Completa un checkout para verlos aqui.")
    else:
        for o in orders:
            st.markdown(
                f"""
                <div class='card' style='margin-bottom: 10px;'>
                    <b>Orden #{o['id']}</b><br>
                    Cliente: {o['customer_name']} ({o['email']})<br>
                    Total: ${o['total']:,.2f}<br>
                    Estado: {o['status']}<br>
                    <span class='muted'>{o['created_at']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

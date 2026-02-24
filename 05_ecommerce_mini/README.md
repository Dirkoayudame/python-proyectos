# E-commerce Mini (Completo)

App funcional con `Streamlit` + `SQLite` para mostrar flujo de tienda completo.

## Incluye

- Catalogo con filtros por texto y categoria.
- Carrito con cantidades y validacion de stock.
- Checkout simulado que crea orden y descuenta inventario.
- Panel admin con PIN para crear/editar productos.
- Historial de pedidos.

## Ejecutar

```bash
cd 05_ecommerce_mini
pip install -r requirements.txt
streamlit run main.py
```

## Base de datos

Se crea automaticamente `ecommerce.db` en la carpeta del proyecto.

## Acceso admin

- PIN por defecto: `1234`
- Recomendada en entorno real:

```bash
export ECOM_ADMIN_PIN="tu-pin-seguro"
```

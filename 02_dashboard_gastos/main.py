import pandas as pd
import plotly.express as px
import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="Dashboard de Gastos", page_icon="📊", layout="wide")

apply_theme()

st.markdown(
    """
    <style>
    .main {background: var(--background-color);} 
    .kpi {
      border: 1px solid color-mix(in srgb, var(--text-color) 16%, transparent);
      border-radius: 14px;
      padding: 12px;
      background: var(--secondary-background-color);
      color: var(--text-color);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Dashboard de Gastos")
st.caption("Visualización financiera con métricas y gráficas")

sample = pd.DataFrame(
    {
        "fecha": pd.to_datetime(
            [
                "2026-01-05",
                "2026-01-09",
                "2026-01-12",
                "2026-01-15",
                "2026-01-19",
                "2026-02-03",
                "2026-02-08",
                "2026-02-13",
                "2026-02-17",
                "2026-02-20",
            ]
        ),
        "tipo": ["Ingreso", "Gasto", "Gasto", "Ingreso", "Gasto", "Ingreso", "Gasto", "Gasto", "Ingreso", "Gasto"],
        "categoria": ["Salario", "Comida", "Transporte", "Freelance", "Ocio", "Salario", "Servicios", "Comida", "Freelance", "Transporte"],
        "monto": [2000, 45, 30, 600, 80, 2000, 120, 55, 650, 38],
    }
)

with st.sidebar:
    st.subheader("Fuente de datos")
    uploaded = st.file_uploader("Sube CSV (fecha,tipo,categoria,monto)", type=["csv"])
    if uploaded:
        df = pd.read_csv(uploaded)
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
        df["monto"] = pd.to_numeric(df["monto"], errors="coerce")
        df = df.dropna(subset=["fecha", "tipo", "categoria", "monto"])
    else:
        df = sample.copy()

    month_filter = st.multiselect(
        "Mes",
        options=sorted(df["fecha"].dt.strftime("%Y-%m").unique()),
        default=sorted(df["fecha"].dt.strftime("%Y-%m").unique()),
    )

if month_filter:
    df = df[df["fecha"].dt.strftime("%Y-%m").isin(month_filter)]

ingresos = df.loc[df["tipo"] == "Ingreso", "monto"].sum()
gastos = df.loc[df["tipo"] == "Gasto", "monto"].sum()
balance = ingresos - gastos
ahorro = ((balance / ingresos) * 100) if ingresos else 0

k1, k2, k3, k4 = st.columns(4)
k1.markdown(f"<div class='kpi'><b>Ingresos</b><h3>${ingresos:,.2f}</h3></div>", unsafe_allow_html=True)
k2.markdown(f"<div class='kpi'><b>Gastos</b><h3>${gastos:,.2f}</h3></div>", unsafe_allow_html=True)
k3.markdown(f"<div class='kpi'><b>Balance</b><h3>${balance:,.2f}</h3></div>", unsafe_allow_html=True)
k4.markdown(f"<div class='kpi'><b>Tasa de ahorro</b><h3>{ahorro:.1f}%</h3></div>", unsafe_allow_html=True)

df_month = df.copy()
df_month["mes"] = df_month["fecha"].dt.strftime("%Y-%m")
summary = df_month.groupby(["mes", "tipo"], as_index=False)["monto"].sum()

left, right = st.columns([1.2, 1])
with left:
    fig_bar = px.bar(
        summary,
        x="mes",
        y="monto",
        color="tipo",
        barmode="group",
        title="Ingresos vs Gastos por mes",
        color_discrete_map={"Ingreso": "#16a34a", "Gasto": "#ef4444"},
    )
    fig_bar.update_layout(legend_title="Tipo", xaxis_title="Mes", yaxis_title="Monto")
    st.plotly_chart(fig_bar, use_container_width=True)

with right:
    gasto_cat = df[df["tipo"] == "Gasto"].groupby("categoria", as_index=False)["monto"].sum()
    if not gasto_cat.empty:
        fig_pie = px.pie(gasto_cat, names="categoria", values="monto", title="Distribución de gastos")
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        empty_state("Sin gastos", "No hay gastos para mostrar con el filtro actual.", "Carga otro CSV o ajusta el filtro de meses.")

st.subheader("Detalle")
st.dataframe(df.sort_values("fecha", ascending=False), use_container_width=True, hide_index=True)

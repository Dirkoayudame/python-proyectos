from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="ETL + Dashboard", page_icon="🔄", layout="wide")

apply_theme()

OUTPUT_PATH = Path(__file__).with_name("cleaned_data.csv")


def sample_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "fecha": [
                "2026-01-02",
                "2026-01-03",
                "2026-01-05",
                "2026-01-05",
                "2026-01-10",
                "2026-02-01",
                "2026-02-07",
                "2026-02-10",
                "2026-02-14",
                "2026-02-21",
                "2026-03-02",
                "2026-03-06",
            ],
            "canal": ["Web", "App", "Web", "Web", "Tienda", "App", "Web", "Tienda", "App", "Web", "Tienda", "App"],
            "region": ["Norte", "Centro", "Norte", "Norte", "Sur", "Centro", "Norte", "Sur", "Centro", "Norte", "Sur", "Centro"],
            "categoria": ["Electronica", "Hogar", "Electronica", "Electronica", "Hogar", "Moda", "Moda", "Hogar", "Moda", "Electronica", "Hogar", "Moda"],
            "monto": [1200, 350, 890, 890, 410, 150, 220, 690, 199, 999, 470, 280],
            "unidades": [2, 1, 1, 1, 1, 2, 2, 1, 1, 1, 1, 2],
        }
    )


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    renamed = {}
    for col in df.columns:
        c = col.strip().lower()
        if c in {"date", "fecha_venta", "fecha venta"}:
            renamed[col] = "fecha"
        elif c in {"channel", "source", "medio"}:
            renamed[col] = "canal"
        elif c in {"zona", "zone", "area"}:
            renamed[col] = "region"
        elif c in {"category", "tipo"}:
            renamed[col] = "categoria"
        elif c in {"amount", "importe", "total", "venta"}:
            renamed[col] = "monto"
        elif c in {"qty", "quantity", "cantidad"}:
            renamed[col] = "unidades"

    if renamed:
        df = df.rename(columns=renamed)
    return df


def run_etl(raw_df: pd.DataFrame, drop_duplicates: bool, drop_negatives: bool) -> tuple[pd.DataFrame, dict]:
    df = raw_df.copy()
    original_rows = len(df)

    df = normalize_columns(df)

    expected_cols = ["fecha", "canal", "region", "categoria", "monto", "unidades"]
    missing_cols = [c for c in expected_cols if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Faltan columnas requeridas: {', '.join(missing_cols)}")

    df = df[expected_cols].copy()

    null_before = int(df.isna().sum().sum())

    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    df["monto"] = pd.to_numeric(df["monto"], errors="coerce")
    df["unidades"] = pd.to_numeric(df["unidades"], errors="coerce")

    for text_col in ["canal", "region", "categoria"]:
        df[text_col] = df[text_col].astype(str).str.strip()

    invalid_date_rows = int(df["fecha"].isna().sum())

    if drop_negatives:
        negative_mask = (df["monto"] < 0) | (df["unidades"] < 0)
        removed_negative = int(negative_mask.sum())
        df = df[~negative_mask]
    else:
        removed_negative = 0

    before_dupes = len(df)
    if drop_duplicates:
        df = df.drop_duplicates()
    removed_dupes = int(before_dupes - len(df))

    before_dropna = len(df)
    df = df.dropna(subset=["fecha", "monto", "unidades"])
    removed_invalid = int(before_dropna - len(df))

    df["unidades"] = df["unidades"].round().astype(int)
    df["ticket_promedio"] = (df["monto"] / df["unidades"].replace(0, pd.NA)).fillna(df["monto"])
    df["mes"] = df["fecha"].dt.strftime("%Y-%m")
    df["trimestre"] = df["fecha"].dt.to_period("Q").astype(str)
    df["dia_semana"] = df["fecha"].dt.day_name()

    quality = {
        "rows_original": int(original_rows),
        "rows_clean": int(len(df)),
        "rows_removed": int(original_rows - len(df)),
        "null_cells_before": int(null_before),
        "invalid_date_rows": int(invalid_date_rows),
        "removed_duplicates": int(removed_dupes),
        "removed_negative": int(removed_negative),
        "removed_invalid_after_parse": int(removed_invalid),
    }

    return df, quality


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

st.title("ETL + Dashboard")
st.caption("Pipeline de datos: extract, transform, load + visualizacion de KPIs")

with st.sidebar:
    st.subheader("Fuente")
    source = st.radio("Origen de datos", ["Demo", "CSV"], horizontal=True)
    uploaded = None
    if source == "CSV":
        uploaded = st.file_uploader("Sube CSV", type=["csv"])

    st.divider()
    st.subheader("Reglas ETL")
    drop_duplicates = st.checkbox("Eliminar duplicados", value=True)
    drop_negatives = st.checkbox("Eliminar montos/unidades negativas", value=True)

raw_df: pd.DataFrame
if source == "CSV" and uploaded is not None:
    raw_df = pd.read_csv(uploaded)
else:
    raw_df = sample_data()

st.markdown("### Extract")
st.write(f"Filas de entrada: **{len(raw_df)}**")
st.dataframe(raw_df.head(20), width="stretch", hide_index=True)

try:
    clean_df, quality = run_etl(raw_df, drop_duplicates=drop_duplicates, drop_negatives=drop_negatives)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

st.markdown("### Transform")
q1, q2, q3, q4 = st.columns(4)
q1.metric("Filas originales", quality["rows_original"])
q2.metric("Filas limpias", quality["rows_clean"])
q3.metric("Filas removidas", quality["rows_removed"])
q4.metric("Duplicados removidos", quality["removed_duplicates"])

st.caption(
    " | ".join(
        [
            f"Celdas nulas iniciales: {quality['null_cells_before']}",
            f"Fechas invalidas: {quality['invalid_date_rows']}",
            f"Registros negativos removidos: {quality['removed_negative']}",
            f"Registros invalidos removidos: {quality['removed_invalid_after_parse']}",
        ]
    )
)

if clean_df.empty:
    empty_state("Sin datos tras ETL", "No quedaron filas validas despues de la limpieza.", "Ajusta reglas ETL o revisa el CSV de entrada.")
    st.stop()

st.dataframe(clean_df.head(20), width="stretch", hide_index=True)

st.markdown("### Load")
clean_df.to_csv(OUTPUT_PATH, index=False)
output_csv = clean_df.to_csv(index=False).encode("utf-8")
st.success(f"Dataset limpio guardado en: {OUTPUT_PATH}")
st.download_button(
    "Descargar CSV limpio",
    data=output_csv,
    file_name="cleaned_data.csv",
    mime="text/csv",
    width="stretch",
)

st.divider()
st.markdown("### Dashboard")

revenue = float(clean_df["monto"].sum())
orders = int(len(clean_df))
units = int(clean_df["unidades"].sum())
avg_ticket = revenue / orders if orders else 0

k1, k2, k3, k4 = st.columns(4)
k1.markdown(f"<div class='card'><b>Ingresos</b><h3>${revenue:,.2f}</h3></div>", unsafe_allow_html=True)
k2.markdown(f"<div class='card'><b>Ordenes</b><h3>{orders}</h3></div>", unsafe_allow_html=True)
k3.markdown(f"<div class='card'><b>Unidades</b><h3>{units}</h3></div>", unsafe_allow_html=True)
k4.markdown(f"<div class='card'><b>Ticket promedio</b><h3>${avg_ticket:,.2f}</h3></div>", unsafe_allow_html=True)

left, right = st.columns([1.3, 1])

with left:
    by_month = clean_df.groupby("mes", as_index=False)["monto"].sum().sort_values("mes")
    fig_month = px.bar(by_month, x="mes", y="monto", title="Ingresos por mes", text_auto=True)
    fig_month.update_layout(xaxis_title="Mes", yaxis_title="Monto")
    st.plotly_chart(fig_month, width="stretch")

with right:
    by_cat = clean_df.groupby("categoria", as_index=False)["monto"].sum().sort_values("monto", ascending=False)
    fig_cat = px.pie(by_cat, names="categoria", values="monto", title="Participacion por categoria")
    st.plotly_chart(fig_cat, width="stretch")

bottom_left, bottom_right = st.columns(2)

with bottom_left:
    by_region = clean_df.groupby("region", as_index=False)["monto"].sum().sort_values("monto", ascending=False)
    fig_region = px.bar(by_region, x="region", y="monto", title="Ingresos por region", text_auto=True)
    st.plotly_chart(fig_region, width="stretch")

with bottom_right:
    by_channel = clean_df.groupby(["canal", "mes"], as_index=False)["monto"].sum()
    fig_channel = px.line(by_channel, x="mes", y="monto", color="canal", markers=True, title="Tendencia por canal")
    st.plotly_chart(fig_channel, width="stretch")

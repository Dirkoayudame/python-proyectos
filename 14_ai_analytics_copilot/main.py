from __future__ import annotations

import re

import pandas as pd
import plotly.express as px
import streamlit as st

from ui_components import empty_state
from ui_theme import apply_theme

st.set_page_config(page_title="AI Analytics Copilot", page_icon="🧠", layout="wide")
apply_theme()


def sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "fecha": pd.date_range("2026-01-01", periods=45, freq="D"),
            "canal": ["Web", "App", "Retail"] * 15,
            "region": ["Norte", "Centro", "Sur"] * 15,
            "ventas": [1200, 980, 760, 1300, 1010, 820, 1280, 990, 840, 1400, 1120, 900, 1490, 1190, 920] * 3,
            "tickets": [40, 33, 28, 42, 35, 30, 41, 34, 31, 46, 36, 33, 49, 39, 34] * 3,
        }
    )


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename = {}
    for c in df.columns:
        cl = c.lower().strip()
        if cl in {"date", "fecha_venta", "day"}:
            rename[c] = "fecha"
        elif cl in {"sales", "revenue", "monto", "amount"}:
            rename[c] = "ventas"
        elif cl in {"channel", "source"}:
            rename[c] = "canal"
        elif cl in {"zone", "area"}:
            rename[c] = "region"
        elif cl in {"orders", "tickets_count", "tx"}:
            rename[c] = "tickets"
    return df.rename(columns=rename)


def detect_numeric(df: pd.DataFrame) -> list[str]:
    out = []
    for c in df.columns:
        if pd.api.types.is_numeric_dtype(df[c]):
            out.append(c)
    return out


def first_existing(df: pd.DataFrame, candidates: list[str], fallback: str | None = None) -> str | None:
    for c in candidates:
        if c in df.columns:
            return c
    return fallback


def run_copilot(df: pd.DataFrame, prompt: str):
    q = prompt.lower().strip()

    num_cols = detect_numeric(df)
    main_metric = first_existing(df, ["ventas", "monto", "revenue"], num_cols[0] if num_cols else None)
    time_col = first_existing(df, ["fecha", "date"])

    if not main_metric:
        return "No detecte columnas numericas para analizar.", None

    if "top" in q or "mejor" in q or "ranking" in q:
        cat = first_existing(df, ["canal", "region", "categoria"], None)
        if cat:
            grouped = df.groupby(cat, as_index=False)[main_metric].sum().sort_values(main_metric, ascending=False).head(10)
            fig = px.bar(grouped, x=cat, y=main_metric, title=f"Top por {cat}", text_auto=True)
            insight = f"Top categorias por {main_metric}: {', '.join(grouped[cat].astype(str).head(3))}."
            return insight, fig

    if any(k in q for k in ["tendencia", "trend", "tiempo", "dia", "mes"]) and time_col:
        work = df.copy()
        work[time_col] = pd.to_datetime(work[time_col], errors="coerce")
        work = work.dropna(subset=[time_col])
        grouped = work.groupby(time_col, as_index=False)[main_metric].sum().sort_values(time_col)
        fig = px.line(grouped, x=time_col, y=main_metric, markers=True, title=f"Tendencia de {main_metric}")
        delta = grouped[main_metric].iloc[-1] - grouped[main_metric].iloc[0] if len(grouped) > 1 else 0
        insight = f"La tendencia de {main_metric} es {'alcista' if delta > 0 else 'estable/bajista'} (delta {delta:,.2f})."
        return insight, fig

    if "promedio" in q or "average" in q:
        avg = float(df[main_metric].mean())
        maxv = float(df[main_metric].max())
        minv = float(df[main_metric].min())
        insight = f"Resumen de {main_metric}: promedio {avg:,.2f}, maximo {maxv:,.2f}, minimo {minv:,.2f}."
        fig = px.histogram(df, x=main_metric, nbins=20, title=f"Distribucion de {main_metric}")
        return insight, fig

    # Default smart summary
    insight = (
        f"Analice {len(df)} filas y {len(df.columns)} columnas. "
        f"Metrica principal detectada: {main_metric}. "
        f"Total: {df[main_metric].sum():,.2f}, promedio: {df[main_metric].mean():,.2f}."
    )
    cat = first_existing(df, ["canal", "region", "categoria"], None)
    if cat:
        grouped = df.groupby(cat, as_index=False)[main_metric].sum().sort_values(main_metric, ascending=False)
        fig = px.pie(grouped, names=cat, values=main_metric, title=f"Participacion por {cat}")
    else:
        fig = px.box(df, y=main_metric, title=f"Distribucion de {main_metric}")
    return insight, fig


st.title("AI Analytics Copilot")
st.caption("Haz preguntas en lenguaje natural y recibe insights + visualizaciones")

with st.sidebar:
    uploaded = st.file_uploader("Sube CSV", type=["csv"])
    use_demo = st.checkbox("Usar demo", value=uploaded is None)

if uploaded is not None:
    df = pd.read_csv(uploaded)
else:
    df = sample_df() if use_demo else pd.DataFrame()

if df.empty:
    empty_state("Sin dataset", "Carga un CSV para iniciar el copiloto.", "Tambien puedes activar Usar demo.")
    st.stop()

df = normalize_columns(df)
if "fecha" in df.columns:
    df["fecha"] = pd.to_datetime(df["fecha"], errors="ignore")

st.dataframe(df.head(25), width="stretch", hide_index=True)

prompt = st.text_input(
    "Pregunta al copiloto",
    placeholder="Ej: cual es la tendencia de ventas? / top regiones / promedio de ventas",
)

if st.button("Analizar", type="primary", width="stretch"):
    if not prompt.strip():
        st.warning("Escribe una pregunta.")
    else:
        insight, fig = run_copilot(df, prompt)
        st.markdown("### Insight")
        st.success(insight)
        if fig is not None:
            st.plotly_chart(fig, width="stretch")

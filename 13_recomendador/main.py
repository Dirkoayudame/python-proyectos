from __future__ import annotations

import re

import pandas as pd
import streamlit as st
from ui_theme import apply_theme

st.set_page_config(page_title="Recomendador", page_icon="🎯", layout="wide")

apply_theme()


def sample_items() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "titulo": [
                "Python para Data",
                "FastAPI desde Cero",
                "Visualizacion con Plotly",
                "Machine Learning Practico",
                "SQL para Analitica",
                "Streamlit para Dashboards",
                "NLP con Python",
                "Docker para Devs",
            ],
            "tags": [
                "python data pandas etl",
                "python api backend web",
                "python data plotly dashboard",
                "python ml scikit model",
                "sql data analytics bi",
                "python streamlit dashboard ui",
                "python nlp text ml",
                "devops docker backend deploy",
            ],
            "rating": [4.7, 4.5, 4.6, 4.8, 4.4, 4.7, 4.5, 4.3],
            "nivel": ["Intermedio", "Intermedio", "Basico", "Avanzado", "Basico", "Basico", "Avanzado", "Intermedio"],
        }
    )


def tokenize(text: str) -> set[str]:
    words = re.findall(r"[a-zA-Z0-9_áéíóúÁÉÍÓÚñÑ]{2,}", str(text).lower())
    stop = {"de", "para", "con", "the", "and", "del", "las", "los", "una", "uno"}
    return {w for w in words if w not in stop}


def similarity(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


def recommend(df: pd.DataFrame, selected_title: str, top_n: int = 5) -> pd.DataFrame:
    work = df.copy()
    work["_kw"] = work["tags"].apply(tokenize)

    selected = work[work["titulo"] == selected_title]
    if selected.empty:
        return pd.DataFrame()

    selected_kw = selected.iloc[0]["_kw"]
    selected_rating = float(selected.iloc[0].get("rating", 0) or 0)

    rows = []
    for _, row in work.iterrows():
        if row["titulo"] == selected_title:
            continue
        sim = similarity(selected_kw, row["_kw"])
        rating = float(row.get("rating", 0) or 0)
        score = (sim * 0.75) + ((rating / 5.0) * 0.25)
        rows.append(
            {
                "titulo": row["titulo"],
                "nivel": row.get("nivel", "N/D"),
                "rating": rating,
                "similitud": sim,
                "score_final": score,
            }
        )

    out = pd.DataFrame(rows).sort_values(["score_final", "similitud", "rating"], ascending=False).head(top_n)
    return out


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

st.title("Recomendador")
st.caption("Recomendaciones por similitud de tags (content-based)")

with st.sidebar:
    source = st.radio("Fuente", ["Demo", "CSV"], horizontal=True)
    uploaded = None
    if source == "CSV":
        uploaded = st.file_uploader("Sube CSV", type=["csv"])

if source == "CSV" and uploaded:
    df = pd.read_csv(uploaded)
else:
    df = sample_items()

required = {"titulo", "tags"}
if not required.issubset({c.lower() for c in df.columns}):
    lower_map = {c.lower(): c for c in df.columns}
    missing = [c for c in required if c not in lower_map]
    if missing:
        st.error(f"Faltan columnas obligatorias: {', '.join(missing)}")
        st.stop()

# normalize column names
rename = {}
for c in df.columns:
    if c.lower() == "titulo":
        rename[c] = "titulo"
    elif c.lower() == "tags":
        rename[c] = "tags"
    elif c.lower() == "rating":
        rename[c] = "rating"
    elif c.lower() == "nivel":
        rename[c] = "nivel"
df = df.rename(columns=rename)

if "rating" not in df.columns:
    df["rating"] = 4.0
if "nivel" not in df.columns:
    df["nivel"] = "N/D"

st.markdown("### Catalogo")
st.dataframe(df[["titulo", "tags", "rating", "nivel"]], width="stretch", hide_index=True)

selected = st.selectbox("Item base", df["titulo"].tolist())
top_n = st.slider("Top N", min_value=3, max_value=10, value=5)

if st.button("Recomendar", type="primary", width="stretch"):
    recs = recommend(df, selected, top_n=top_n)
    if recs.empty:
        st.warning("No se pudo generar recomendacion")
    else:
        st.markdown("### Recomendaciones")
        st.dataframe(recs, width="stretch", hide_index=True)

        best = recs.iloc[0]
        st.markdown(
            f"<div class='card'><b>Mejor sugerencia:</b> {best['titulo']}<br>Score final: {best['score_final']:.3f}</div>",
            unsafe_allow_html=True,
        )

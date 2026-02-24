from __future__ import annotations

import re
from collections import Counter

import pandas as pd
import plotly.express as px
import streamlit as st
from ui_theme import apply_theme

st.set_page_config(page_title="Analisis de Sentimientos", page_icon="🧠", layout="wide")

apply_theme()

POSITIVE_WORDS = {
    "excelente", "genial", "increible", "bueno", "mejor", "rapido", "feliz", "encanta", "perfecto",
    "recomendado", "util", "facil", "amable", "cumple", "eficiente", "gusto", "positivo", "maravilloso",
}
NEGATIVE_WORDS = {
    "malo", "horrible", "lento", "terrible", "odio", "deficiente", "falla", "caro", "problema",
    "bug", "error", "pesimo", "frustrante", "dificil", "negativo", "molesto", "nunca", "fatal",
}


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-ZáéíóúÁÉÍÓÚñÑ]+", text.lower())


def predict_sentiment(text: str) -> dict:
    tokens = tokenize(text)
    if not tokens:
        return {"label": "Neutro", "score": 0, "positive_hits": 0, "negative_hits": 0}

    counts = Counter(tokens)
    positive_hits = sum(counts[w] for w in POSITIVE_WORDS if w in counts)
    negative_hits = sum(counts[w] for w in NEGATIVE_WORDS if w in counts)
    score = positive_hits - negative_hits

    if score > 0:
        label = "Positivo"
    elif score < 0:
        label = "Negativo"
    else:
        label = "Neutro"

    return {
        "label": label,
        "score": score,
        "positive_hits": positive_hits,
        "negative_hits": negative_hits,
    }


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

st.title("Analisis de Sentimientos")
st.caption("Clasificador baseline por lexicon para reseñas y comentarios")

single_tab, batch_tab = st.tabs(["Texto individual", "Lote CSV"])

with single_tab:
    text = st.text_area("Escribe una reseña", value="El producto es excelente, rapido y muy util.")
    if st.button("Analizar", type="primary", width="stretch"):
        pred = predict_sentiment(text)

        c1, c2, c3 = st.columns(3)
        c1.metric("Sentimiento", pred["label"])
        c2.metric("Score", pred["score"])
        c3.metric("Palabras clave", pred["positive_hits"] + pred["negative_hits"])

        st.markdown(
            f"<div class='card'><b>Detalle</b><br>Positivas detectadas: {pred['positive_hits']}<br>Negativas detectadas: {pred['negative_hits']}</div>",
            unsafe_allow_html=True,
        )

with batch_tab:
    st.write("CSV esperado: columna `texto` (acepta tambien `review`, `comentario`, `opinion`).")
    uploaded = st.file_uploader("Sube CSV", type=["csv"])

    if uploaded:
        df = pd.read_csv(uploaded)
        lower_cols = {c.lower().strip(): c for c in df.columns}
        text_col = None
        for candidate in ["texto", "review", "comentario", "opinion"]:
            if candidate in lower_cols:
                text_col = lower_cols[candidate]
                break

        if not text_col:
            st.error("No encontro columna de texto. Usa: texto/review/comentario/opinion")
        else:
            work = df[[text_col]].copy()
            work[text_col] = work[text_col].astype(str)

            preds = work[text_col].apply(predict_sentiment)
            work["sentimiento"] = preds.apply(lambda x: x["label"])
            work["score"] = preds.apply(lambda x: x["score"])
            work["hits_pos"] = preds.apply(lambda x: x["positive_hits"])
            work["hits_neg"] = preds.apply(lambda x: x["negative_hits"])

            total = len(work)
            by_sent = work["sentimiento"].value_counts().rename_axis("sentimiento").reset_index(name="cantidad")
            avg_score = float(work["score"].mean()) if total else 0.0

            k1, k2, k3 = st.columns(3)
            k1.metric("Registros", total)
            k2.metric("Score promedio", f"{avg_score:.2f}")
            k3.metric("Positivos", int((work["sentimiento"] == "Positivo").sum()))

            fig = px.pie(by_sent, names="sentimiento", values="cantidad", title="Distribucion de sentimientos")
            st.plotly_chart(fig, width="stretch")

            st.dataframe(work, width="stretch", hide_index=True)

            csv_out = work.to_csv(index=False).encode("utf-8")
            st.download_button("Descargar resultados", data=csv_out, file_name="sentimientos_resultado.csv", mime="text/csv", width="stretch")
    else:
        demo = pd.DataFrame(
            {
                "texto": [
                    "Excelente servicio y atencion",
                    "Malo, llega tarde y con errores",
                    "Cumple con lo esperado",
                    "No me gusto nada, pesimo",
                ]
            }
        )
        st.dataframe(demo, width="stretch", hide_index=True)

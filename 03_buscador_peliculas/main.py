import re

import requests
import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="Buscador de Películas", page_icon="🎬", layout="wide")

apply_theme()

st.markdown(
    """
    <style>
    .main {background: var(--background-color);} 
    .card {
      border: 1px solid color-mix(in srgb, var(--text-color) 16%, transparent);
      border-radius: 14px;
      padding: 12px;
      margin-bottom: 10px;
      background: var(--secondary-background-color);
      color: var(--text-color);
    }
    .muted {color: var(--text-color); opacity: 0.78; font-size: 0.9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Buscador de Películas y Series")
st.caption("Demo visual consumiendo API pública de TVMaze")

query = st.text_input("Buscar título", value="batman")
limit = st.slider("Cantidad de resultados", min_value=3, max_value=20, value=8)

if st.button("Buscar", type="primary"):
    st.session_state["go"] = True

if st.session_state.get("go") and query.strip():
    with st.spinner("Consultando API..."):
        try:
            response = requests.get(
                "https://api.tvmaze.com/search/shows",
                params={"q": query.strip()},
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()[:limit]
        except requests.RequestException as exc:
            st.error(f"No se pudo consultar la API: {exc}")
            data = []

    if not data:
        empty_state("Sin resultados", "No encontramos coincidencias para esa busqueda.", "Prueba otro titulo o reduce la cantidad de filtros.")
    else:
        cols = st.columns(2)
        for i, item in enumerate(data):
            show = item.get("show", {})
            name = show.get("name", "Sin título")
            rating = show.get("rating", {}).get("average") or "N/A"
            genres = ", ".join(show.get("genres", [])) or "Sin género"
            premiered = show.get("premiered", "Fecha desconocida")
            image = (show.get("image") or {}).get("medium")
            summary = re.sub("<.*?>", "", show.get("summary", "Sin descripción"))

            with cols[i % 2]:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                if image:
                    st.image(image, use_container_width=True)
                st.subheader(name)
                st.markdown(f"<span class='muted'>⭐ {rating} | {genres} | Estreno: {premiered}</span>", unsafe_allow_html=True)
                st.write(summary[:220] + ("..." if len(summary) > 220 else ""))
                official = show.get("officialSite") or show.get("url")
                if official:
                    st.link_button("Ver más", official, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
else:
    empty_state("Listo para buscar", "Escribe un titulo para iniciar.", "Presiona Buscar para consultar la API.")

import streamlit as st

from ui_components import empty_state, filter_projects, kpi_row, render_project_grid, section_title
from ui_theme import apply_theme

st.set_page_config(page_title="Python Portfolio Suite", page_icon="🚀", layout="wide")
apply_theme()

st.markdown(
    """
    <style>
      .hero-title {
        margin: 0;
        font-size: clamp(1.8rem, 2.3vw, 2.5rem);
        line-height: 1.2;
      }
      .hero-sub {
        margin-top: 6px;
        opacity: 0.82;
      }
      .hero-badges {
        margin-top: 10px;
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
      }
      .tag-mini {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 999px;
        border: 1px solid color-mix(in srgb, var(--primary-color) 36%, color-mix(in srgb, var(--text-color) 16%, transparent));
        background: linear-gradient(180deg, color-mix(in srgb, var(--primary-color) 20%, transparent), color-mix(in srgb, var(--secondary-background-color) 90%, transparent));
        color: var(--text-color);
        font-size: 0.8rem;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

base_projects = [
    {
        "title": "✅ Todo Moderno",
        "desc": "Gestion de tareas con prioridades, filtros y progreso visual.",
        "tags": ["Streamlit", "Pandas"],
        "page": "pages/1_Todo_Moderno.py",
        "group": "Base",
    },
    {
        "title": "📊 Dashboard de Gastos",
        "desc": "KPIs financieros con graficas interactivas y carga de CSV.",
        "tags": ["Streamlit", "Plotly"],
        "page": "pages/2_Dashboard_Gastos.py",
        "group": "Base",
    },
    {
        "title": "🎬 Buscador de Peliculas",
        "desc": "Consulta API publica y presenta resultados en tarjetas visuales.",
        "tags": ["Streamlit", "Requests"],
        "page": "pages/3_Buscador_Peliculas.py",
        "group": "Base",
    },
]

new_projects = [
    {
        "title": "🧩 API REST de Tareas",
        "desc": "FastAPI + SQLite + JWT con frontend Streamlit.",
        "tags": ["FastAPI", "SQLite", "JWT"],
        "page": "pages/4_API_REST_Tareas.py",
        "group": "Agregados",
    },
    {
        "title": "🛒 E-commerce Mini",
        "desc": "Tienda con carrito, checkout simulado y admin.",
        "tags": ["Backend", "CRUD", "Pagos"],
        "page": "pages/5_Ecommerce_Mini.py",
        "group": "Agregados",
    },
    {
        "title": "📌 Kanban Tipo Trello",
        "desc": "Tablero funcional con columnas y edicion de cards.",
        "tags": ["Kanban", "UX", "Estado"],
        "page": "pages/6_Kanban_Trello.py",
        "group": "Agregados",
    },
    {
        "title": "📅 Sistema de Reservas",
        "desc": "Agenda de citas con disponibilidad y panel admin.",
        "tags": ["Calendario", "Email", "CRUD"],
        "page": "pages/7_Sistema_Reservas.py",
        "group": "Agregados",
    },
    {
        "title": "🔄 ETL + Dashboard",
        "desc": "Pipeline ETL con limpieza, carga y KPIs visuales.",
        "tags": ["ETL", "Pandas", "Plotly"],
        "page": "pages/8_ETL_Dashboard.py",
        "group": "Agregados",
    },
    {
        "title": "🧠 Analisis de Sentimientos",
        "desc": "Clasificacion baseline de reseñas individuales y por lote.",
        "tags": ["NLP", "Pandas", "Plotly"],
        "page": "pages/9_Analisis_Sentimientos.py",
        "group": "Agregados",
    },
    {
        "title": "📚 Chatbot RAG",
        "desc": "RAG baseline local con indexacion y retrieval por keywords.",
        "tags": ["RAG", "LLM", "Streamlit"],
        "page": "pages/10_Chatbot_RAG.py",
        "group": "Agregados",
    },
    {
        "title": "💲 Monitor de Precios",
        "desc": "Seguimiento de precios, historico y alertas por objetivo.",
        "tags": ["Scraping", "Alertas", "Plotly"],
        "page": "pages/11_Monitor_Precios.py",
        "group": "Agregados",
    },
    {
        "title": "📦 Inventario + Reportes",
        "desc": "Control de stock, movimientos y reportes exportables.",
        "tags": ["Inventario", "Reportes", "Plotly"],
        "page": "pages/12_Inventario_Reportes.py",
        "group": "Agregados",
    },
    {
        "title": "🎯 Recomendador",
        "desc": "Motor de recomendaciones por similitud de contenido.",
        "tags": ["Recomendaciones", "ML", "Pandas"],
        "page": "pages/13_Recomendador.py",
        "group": "Agregados",
    },
    {
        "title": "🧠 AI Analytics Copilot",
        "desc": "Preguntas en lenguaje natural sobre CSV con insights y graficas.",
        "tags": ["AI", "Pandas", "Plotly"],
        "page": "pages/14_AI_Analytics_Copilot.py",
        "group": "Agregados",
    },
    {
        "title": "📡 Realtime Ops Monitor",
        "desc": "Monitoreo operativo en vivo (simulado) con alertas y SLA.",
        "tags": ["Realtime", "Observabilidad", "Plotly"],
        "page": "pages/15_Realtime_Ops_Monitor.py",
        "group": "Agregados",
    },
    {
        "title": "📄 Document Intelligence Suite",
        "desc": "Extraccion estructurada y validacion de documentos.",
        "tags": ["OCR", "NLP", "JSON"],
        "page": "pages/16_Document_Intelligence.py",
        "group": "Agregados",
    },
]

all_projects = base_projects + new_projects
all_tags = sorted({tag for p in all_projects for tag in p["tags"]})

if "favorites" not in st.session_state:
    st.session_state["favorites"] = set()

with st.sidebar:
    st.subheader("Navegacion")
    query = st.text_input("Buscar proyecto", placeholder="Ej. FastAPI, ETL, inventario...")
    selected_tags = st.multiselect("Filtrar por stack", options=all_tags)
    group_filter = st.radio("Grupo", ["Todos", "Base", "Agregados"], horizontal=True)
    sort_by = st.selectbox("Ordenar", ["Default", "A-Z", "Mas tags", "Menos tags"])
    only_favorites = st.checkbox("Solo favoritos")
    st.divider()
    st.subheader("Quick Open")
    quick_project = st.selectbox("Proyecto", options=[p["title"] for p in all_projects], index=0)
    quick_map = {p["title"]: p["page"] for p in all_projects}
    st.page_link(quick_map[quick_project], label="Abrir seleccionado", icon="🚀")

st.markdown(
    f"""
    <div class='glass-panel'>
      <h1 class='hero-title'>Python Portfolio Suite</h1>
      <div class='hero-sub'>Coleccion de proyectos visuales con enfoque producto, datos y backend.</div>
      <div class='hero-badges'>
        <span class='tag-mini'>{len(all_projects)} proyectos</span>
        <span class='tag-mini'>{len(all_tags)} stacks</span>
        <span class='tag-mini'>Busqueda y filtros activos</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

filtered = filter_projects(all_projects, query=query, selected_tags=selected_tags)
if group_filter != "Todos":
    filtered = [p for p in filtered if p["group"] == group_filter]

if only_favorites:
    favorites = st.session_state.get("favorites", set())
    filtered = [p for p in filtered if p["page"] in favorites]

if sort_by == "A-Z":
    filtered = sorted(filtered, key=lambda x: x["title"].lower())
elif sort_by == "Mas tags":
    filtered = sorted(filtered, key=lambda x: len(x["tags"]), reverse=True)
elif sort_by == "Menos tags":
    filtered = sorted(filtered, key=lambda x: len(x["tags"]))

kpi_row(
    [
        ("Apps", str(len(all_projects))),
        ("Stacks", str(len(all_tags))),
        ("Favoritos", str(len(st.session_state.get("favorites", set())))),
        ("Visibles", str(len(filtered))),
    ]
)

base_filtered = [p for p in filtered if p["group"] == "Base"]
new_filtered = [p for p in filtered if p["group"] == "Agregados"]

if base_filtered:
    section_title("Proyectos Base")
    render_project_grid(base_filtered, cols_count=3)

if base_filtered and new_filtered:
    st.divider()

if new_filtered:
    section_title("Proyectos Agregados")
    render_project_grid(new_filtered, cols_count=2)

if not filtered:
    empty_state("Sin resultados", "No hay resultados para esos filtros.", "Prueba quitando algun filtro o cambiando la busqueda.")

st.divider()
section_title("Ejecutar")
st.code("cd ~/Desktop/proyectos-python-portfolio && pip install -r requirements.txt && streamlit run home.py", language="bash")

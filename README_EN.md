# Python Portfolio Projects (Recruiter Edition)

A professional portfolio suite with **16 Streamlit apps** covering product thinking, backend APIs, data pipelines, and practical AI use cases.

## Quick Start

```bash
cd ~/Desktop/proyectos-python-portfolio
pip install -r requirements.txt
streamlit run home.py
```

Open: `http://localhost:8501`

## What This Portfolio Demonstrates

- End-to-end app delivery (UI + logic + persistence).
- Backend/API skills (`FastAPI`, auth, CRUD, SQLite).
- Data engineering workflow (ETL, cleaning, KPI dashboards).
- Applied AI patterns (RAG baseline, sentiment analysis, document extraction).
- Product-oriented UX (filters, quick navigation, empty states, admin flows).

## Highlight Apps

- `04_api_rest_tareas_fastapi`: FastAPI + JWT + SQLite + Streamlit frontend.
- `05_ecommerce_mini`: catalog, cart, checkout simulation, admin inventory.
- `08_etl_dashboard`: extract-transform-load with analytics output.
- `10_chatbot_rag`: local retrieval baseline with explainable context.
- `14_ai_analytics_copilot`: natural-language analytics over CSV.
- `15_realtime_ops_monitor`: real-time ops simulation (SLA/alerts/trends).
- `16_document_intelligence_suite`: structured extraction + validation + JSON export.

## Run Any App Individually

```bash
cd 14_ai_analytics_copilot
pip install -r requirements.txt
streamlit run main.py
```

Use the same pattern for folders `01` to `16`.

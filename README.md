# Proyectos Python para Portafolio

Suite de **16 aplicaciones** orientadas a portafolio profesional (data, backend, IA y producto), todas navegables desde una sola portada en Streamlit.

## Ejecutar la suite completa

```bash
cd ~/Desktop/proyectos-python-portfolio
pip install -r requirements.txt
streamlit run home.py
```

## Proyectos incluidos

1. `01_todo_moderno`
- Gestor de tareas con prioridades, filtros y progreso.
- Stack: `streamlit`, `pandas`.

2. `02_dashboard_gastos`
- Dashboard financiero con KPIs y visualizaciones por mes/categoría.
- Stack: `streamlit`, `plotly`, `pandas`.

3. `03_buscador_peliculas`
- Búsqueda de películas/series con API pública y cards visuales.
- Stack: `streamlit`, `requests`.

4. `04_api_rest_tareas_fastapi`
- API real con `FastAPI + SQLite + JWT` y frontend Streamlit.
- Stack: `fastapi`, `uvicorn`, `sqlite`, `streamlit`.

5. `05_ecommerce_mini`
- E-commerce funcional con catálogo, carrito, checkout simulado y admin.
- Stack: `streamlit`, `sqlite`.

6. `06_kanban_trello`
- Kanban funcional con columnas, edición, movimiento y persistencia.
- Stack: `streamlit`, `sqlite`.

7. `07_sistema_reservas`
- Agenda de reservas con disponibilidad, cancelación y panel admin.
- Stack: `streamlit`, `sqlite`.

8. `08_etl_dashboard`
- Flujo ETL (extract/transform/load) + dashboard de KPIs.
- Stack: `streamlit`, `pandas`, `plotly`.

9. `09_analisis_sentimientos`
- Clasificación de sentimiento (texto individual y por lote CSV).
- Stack: `streamlit`, `pandas`, `plotly`.

10. `10_chatbot_rag`
- RAG baseline local (indexación, retrieval y respuesta con contexto).
- Stack: `streamlit`.

11. `11_monitor_precios`
- Seguimiento de precios con histórico y alertas por objetivo.
- Stack: `streamlit`, `pandas`, `plotly`, `sqlite`.

12. `12_inventario_reportes`
- Inventario con movimientos, alertas de stock y reportes exportables.
- Stack: `streamlit`, `pandas`, `plotly`, `sqlite`.

13. `13_recomendador`
- Recomendador content-based por similitud de tags.
- Stack: `streamlit`, `pandas`.

14. `14_ai_analytics_copilot`
- Copiloto analítico: preguntas en lenguaje natural sobre CSV + visuales.
- Stack: `streamlit`, `pandas`, `plotly`.

15. `15_realtime_ops_monitor`
- Monitor operativo en tiempo real (simulado) con alertas y tendencias.
- Stack: `streamlit`, `pandas`, `plotly`.

16. `16_document_intelligence_suite`
- Extracción estructurada de documentos (texto/TXT), validaciones y JSON.
- Stack: `streamlit`, `pandas`.

## Ejecutar un proyecto individual

```bash
cd 05_ecommerce_mini
pip install -r requirements.txt
streamlit run main.py
```

Puedes repetir ese patrón en cualquier carpeta del `01` al `16`.

## Landing HTML Pro

También puedes presentar el portafolio con una landing estática:

```bash
open portfolio_pro.html
```

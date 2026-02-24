from __future__ import annotations

import random
import time
from collections import deque

import pandas as pd
import plotly.express as px
import streamlit as st

from ui_components import empty_state
from ui_theme import apply_theme

st.set_page_config(page_title="Realtime Ops Monitor", page_icon="📡", layout="wide")
apply_theme()

if "ops_history" not in st.session_state:
    st.session_state.ops_history = deque(maxlen=180)

if "ops_services" not in st.session_state:
    st.session_state.ops_services = [
        {"name": "api-gateway", "status": "OK", "latency": 120, "error_rate": 0.4, "cpu": 48},
        {"name": "payments", "status": "OK", "latency": 180, "error_rate": 0.7, "cpu": 56},
        {"name": "notifications", "status": "WARN", "latency": 260, "error_rate": 1.6, "cpu": 62},
        {"name": "search", "status": "OK", "latency": 140, "error_rate": 0.5, "cpu": 52},
    ]


def tick() -> None:
    now = pd.Timestamp.utcnow()
    for svc in st.session_state.ops_services:
        svc["latency"] = max(50, int(svc["latency"] + random.randint(-20, 30)))
        svc["cpu"] = max(10, min(98, int(svc["cpu"] + random.randint(-6, 8))))
        svc["error_rate"] = max(0.0, round(svc["error_rate"] + random.uniform(-0.25, 0.35), 2))

        if svc["error_rate"] > 2.2 or svc["latency"] > 320:
            svc["status"] = "CRIT"
        elif svc["error_rate"] > 1.2 or svc["latency"] > 240:
            svc["status"] = "WARN"
        else:
            svc["status"] = "OK"

        st.session_state.ops_history.append(
            {
                "ts": now,
                "service": svc["name"],
                "latency": svc["latency"],
                "cpu": svc["cpu"],
                "error_rate": svc["error_rate"],
                "status": svc["status"],
            }
        )


def status_color(status: str) -> str:
    return {"OK": "#10b981", "WARN": "#f59e0b", "CRIT": "#ef4444"}.get(status, "#94a3b8")


st.title("Realtime Ops Monitor")
st.caption("Monitoreo operativo en vivo (simulacion) con alertas y SLA")

with st.sidebar:
    auto = st.checkbox("Auto-refresh", value=False)
    refresh_sec = st.slider("Intervalo (seg)", min_value=2, max_value=10, value=4)

c1, c2 = st.columns([1, 1])
if c1.button("Actualizar ahora", width="stretch"):
    tick()

if c2.button("Reiniciar simulacion", width="stretch"):
    st.session_state.ops_history.clear()
    st.rerun()

if auto:
    tick()
    time.sleep(refresh_sec)
    st.rerun()

if not st.session_state.ops_history:
    # seed one frame
    tick()

frame = pd.DataFrame(list(st.session_state.ops_history))
if frame.empty:
    empty_state("Sin telemetria", "Aun no hay eventos de monitoreo.", "Presiona Actualizar ahora para iniciar.")
    st.stop()

latest = pd.DataFrame(st.session_state.ops_services)

s1, s2, s3, s4 = st.columns(4)
s1.metric("Servicios", len(latest))
s2.metric("Latencia promedio", f"{latest['latency'].mean():.0f} ms")
s3.metric("Error promedio", f"{latest['error_rate'].mean():.2f}%")
s4.metric("CRIT", int((latest["status"] == "CRIT").sum()))

st.markdown("### Estado actual")
for _, row in latest.iterrows():
    color = status_color(row["status"])
    st.markdown(
        f"<div class='glass-panel' style='margin-bottom:8px; border-color:{color};'><b>{row['name']}</b> | Estado: <b style='color:{color};'>{row['status']}</b> | Latencia: {row['latency']} ms | Error: {row['error_rate']}% | CPU: {row['cpu']}%</div>",
        unsafe_allow_html=True,
    )

st.markdown("### Tendencias")
left, right = st.columns(2)
with left:
    fig_lat = px.line(frame, x="ts", y="latency", color="service", title="Latencia por servicio")
    st.plotly_chart(fig_lat, width="stretch")
with right:
    fig_err = px.line(frame, x="ts", y="error_rate", color="service", title="Error rate por servicio")
    st.plotly_chart(fig_err, width="stretch")

st.markdown("### Eventos recientes")
st.dataframe(frame.sort_values("ts", ascending=False).head(50), width="stretch", hide_index=True)

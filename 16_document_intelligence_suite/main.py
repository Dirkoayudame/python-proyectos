from __future__ import annotations

import json
import re
from typing import Any

import pandas as pd
import streamlit as st

from ui_components import empty_state
from ui_theme import apply_theme

st.set_page_config(page_title="Document Intelligence Suite", page_icon="📄", layout="wide")
apply_theme()


PATTERNS = {
    "invoice_number": [r"factura\s*[:#]?\s*([A-Z0-9\-]+)", r"invoice\s*[:#]?\s*([A-Z0-9\-]+)"],
    "date": [r"fecha\s*[:#]?\s*([0-9]{4}-[0-9]{2}-[0-9]{2})", r"date\s*[:#]?\s*([0-9]{4}-[0-9]{2}-[0-9]{2})"],
    "vendor": [r"proveedor\s*[:#]?\s*([A-Za-z0-9\s\.,\-]+)", r"vendor\s*[:#]?\s*([A-Za-z0-9\s\.,\-]+)"],
    "client": [r"cliente\s*[:#]?\s*([A-Za-z0-9\s\.,\-]+)", r"client\s*[:#]?\s*([A-Za-z0-9\s\.,\-]+)"],
    "subtotal": [r"subtotal\s*[:$]?\s*([0-9]+(?:\.[0-9]{1,2})?)"],
    "tax": [r"(?:iva|tax)\s*[:$]?\s*([0-9]+(?:\.[0-9]{1,2})?)"],
    "total": [r"total\s*[:$]?\s*([0-9]+(?:\.[0-9]{1,2})?)"],
}


def extract_fields(text: str) -> dict[str, Any]:
    data: dict[str, Any] = {}
    low = text.lower()
    for field, pats in PATTERNS.items():
        value = None
        for pat in pats:
            m = re.search(pat, low, flags=re.IGNORECASE)
            if m:
                value = m.group(1).strip()
                break
        data[field] = value

    # basic validations
    validations = {
        "has_total": data.get("total") is not None,
        "has_invoice_number": data.get("invoice_number") is not None,
    }

    # numeric normalization
    for n in ["subtotal", "tax", "total"]:
        if data.get(n) is not None:
            try:
                data[n] = float(data[n])
            except ValueError:
                data[n] = None

    if data.get("subtotal") is not None and data.get("tax") is not None and data.get("total") is not None:
        calc = round(float(data["subtotal"]) + float(data["tax"]), 2)
        validations["totals_match"] = abs(calc - float(data["total"])) <= 0.05
    else:
        validations["totals_match"] = False

    return {"fields": data, "validations": validations}


st.title("Document Intelligence Suite")
st.caption("Extraccion estructurada y validacion de documentos (baseline)")

mode = st.radio("Fuente", ["Pegar texto", "Subir TXT"], horizontal=True)
text = ""

if mode == "Pegar texto":
    text = st.text_area(
        "Contenido del documento",
        height=240,
        placeholder="Factura: F-2026-003\nFecha: 2026-02-20\nProveedor: ACME SA\nCliente: Demo Corp\nSubtotal: 1200\nIVA: 192\nTotal: 1392",
    )
else:
    file = st.file_uploader("Sube archivo TXT", type=["txt"])
    if file is not None:
        text = file.getvalue().decode("utf-8", errors="ignore")
        st.text_area("Vista previa", value=text, height=240, disabled=True)

if st.button("Extraer", type="primary", width="stretch"):
    if not text.strip():
        empty_state("Sin documento", "No hay texto para procesar.", "Pega texto o sube un TXT.")
    else:
        result = extract_fields(text)
        fields = result["fields"]
        validations = result["validations"]

        st.markdown("### Campos extraidos")
        st.json(fields)

        st.markdown("### Validaciones")
        c1, c2, c3 = st.columns(3)
        c1.metric("Total detectado", "Sí" if validations["has_total"] else "No")
        c2.metric("Folio detectado", "Sí" if validations["has_invoice_number"] else "No")
        c3.metric("Totales consistentes", "Sí" if validations["totals_match"] else "No")

        flat = pd.DataFrame([{
            **fields,
            **{f"val_{k}": v for k, v in validations.items()},
        }])
        st.dataframe(flat, width="stretch", hide_index=True)

        st.download_button(
            "Descargar JSON",
            data=json.dumps(result, indent=2, ensure_ascii=False),
            file_name="document_extraction.json",
            mime="application/json",
            width="stretch",
        )
else:
    empty_state("Listo para extraer", "Carga un documento o pega texto para iniciar.", "Presiona Extraer para obtener campos estructurados.")

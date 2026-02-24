from __future__ import annotations

import re
from pathlib import Path

import streamlit as st
from ui_theme import apply_theme
from ui_components import empty_state

st.set_page_config(page_title="Chatbot RAG", page_icon="📚", layout="wide")

apply_theme()


def read_uploaded_file(file) -> str:
    suffix = Path(file.name).suffix.lower()
    data = file.getvalue()

    if suffix in {".txt", ".md", ".py", ".json", ".csv"}:
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError:
            return data.decode("latin-1", errors="ignore")

    return ""


def chunk_text(text: str, max_chars: int = 700) -> list[str]:
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
    chunks: list[str] = []
    current = ""

    for block in blocks:
        if len(current) + len(block) + 2 <= max_chars:
            current = f"{current}\n\n{block}".strip()
        else:
            if current:
                chunks.append(current)
            if len(block) <= max_chars:
                current = block
            else:
                # fallback split by sentence-like pieces
                parts = re.split(r"(?<=[\.!?])\s+", block)
                temp = ""
                for part in parts:
                    if len(temp) + len(part) + 1 <= max_chars:
                        temp = f"{temp} {part}".strip()
                    else:
                        if temp:
                            chunks.append(temp)
                        temp = part
                current = temp

    if current:
        chunks.append(current)

    return chunks


def keywords(text: str) -> set[str]:
    toks = re.findall(r"[a-zA-Z0-9_áéíóúÁÉÍÓÚñÑ]{3,}", text.lower())
    stop = {
        "para", "como", "esta", "este", "sobre", "donde", "cuando", "porque", "the", "with", "from",
        "and", "que", "por", "una", "uno", "los", "las", "del", "con", "sin", "pero", "sus", "your",
    }
    return {t for t in toks if t not in stop}


def retrieve(question: str, docs: list[dict], top_k: int = 3) -> list[dict]:
    qk = keywords(question)
    if not qk:
        return docs[:top_k]

    ranked = []
    for d in docs:
        ck = d["kw"]
        overlap = len(qk & ck)
        union = len(qk | ck) or 1
        score = overlap / union
        ranked.append((score, overlap, d))

    ranked.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return [d for score, overlap, d in ranked if overlap > 0][:top_k] or [r[2] for r in ranked[:top_k]]


def answer_from_context(question: str, context_chunks: list[dict]) -> str:
    if not context_chunks:
        return "No encontre contexto suficiente en los documentos cargados."

    lines = [
        "Respuesta basada en documentos cargados:",
        "",
    ]
    for i, ch in enumerate(context_chunks, start=1):
        snippet = ch["text"]
        if len(snippet) > 240:
            snippet = snippet[:240].rstrip() + "..."
        lines.append(f"{i}. ({ch['source']}) {snippet}")

    lines.append("")
    lines.append(f"Pregunta: {question}")
    lines.append("Nota: esta es una respuesta extractiva simple (RAG baseline).")
    return "\n".join(lines)


if "kb" not in st.session_state:
    st.session_state.kb = []
if "chat" not in st.session_state:
    st.session_state.chat = []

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

st.title("Chatbot RAG")
st.caption("RAG baseline local: carga documentos, recupera contexto y responde")

with st.sidebar:
    files = st.file_uploader("Carga archivos (.txt, .md, .csv, .py, .json)", type=["txt", "md", "csv", "py", "json"], accept_multiple_files=True)

    if st.button("Indexar archivos", width="stretch"):
        kb = []
        for file in files or []:
            text = read_uploaded_file(file)
            if not text.strip():
                continue
            for chunk in chunk_text(text):
                kb.append({"source": file.name, "text": chunk, "kw": keywords(chunk)})

        st.session_state.kb = kb
        st.success(f"Indexacion completada: {len(kb)} chunks")

    if st.button("Limpiar conocimiento", width="stretch"):
        st.session_state.kb = []
        st.session_state.chat = []
        st.rerun()

st.write(f"Chunks indexados: **{len(st.session_state.kb)}**")

question = st.text_input("Pregunta", placeholder="Ejemplo: cual es el proceso de deploy?")
if st.button("Preguntar", type="primary", width="stretch"):
    if not st.session_state.kb:
        st.error("Primero indexa al menos un archivo.")
    elif not question.strip():
        st.error("Escribe una pregunta.")
    else:
        ctx = retrieve(question, st.session_state.kb, top_k=3)
        answer = answer_from_context(question, ctx)
        st.session_state.chat.append({"q": question, "a": answer, "ctx": ctx})

if st.session_state.chat:
    st.markdown("### Conversacion")
    for i, turn in enumerate(reversed(st.session_state.chat), start=1):
        st.markdown(f"<div class='card'><b>P{i}:</b> {turn['q']}<br><pre>{turn['a']}</pre></div>", unsafe_allow_html=True)

        with st.expander(f"Contexto usado P{i}"):
            for j, c in enumerate(turn["ctx"], start=1):
                st.markdown(f"**{j}. {c['source']}**")
                st.write(c["text"])
else:
    empty_state("Base de conocimiento vacia", "Aun no hay documentos indexados.", "Carga archivos y presiona Indexar archivos.")

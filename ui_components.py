from __future__ import annotations

import re

import streamlit as st


EMOJI_PREFIX = re.compile(r"^[^\w\s]+\s*")


def clean_title(title: str) -> str:
    return EMOJI_PREFIX.sub("", title).strip()


def section_title(text: str) -> None:
    st.subheader(text)


def kpi_row(items: list[tuple[str, str]]) -> None:
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items):
        col.metric(label, value)


def empty_state(title: str, message: str, cta: str | None = None) -> None:
    cta_html = f"<div style='opacity:.78; margin-top:6px;'>{cta}</div>" if cta else ""
    st.markdown(
        f"""
        <div class='glass-panel' style='padding:14px 16px; border-style:dashed;'>
          <div style='font-weight:600; margin-bottom:4px;'>{title}</div>
          <div style='opacity:.86;'>{message}</div>
          {cta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def filter_projects(projects: list[dict], query: str, selected_tags: list[str]) -> list[dict]:
    q = query.strip().lower()
    out = []
    for p in projects:
        title = clean_title(p["title"]).lower()
        desc = p["desc"].lower()
        tags = [t.lower() for t in p["tags"]]

        query_ok = not q or q in title or q in desc or any(q in t for t in tags)
        tags_ok = not selected_tags or any(tag in p["tags"] for tag in selected_tags)
        if query_ok and tags_ok:
            out.append(p)
    return out


def render_project_grid(items: list[dict], cols_count: int = 3) -> None:
    for i in range(0, len(items), cols_count):
        cols = st.columns(cols_count)
        for col, item in zip(cols, items[i : i + cols_count]):
            with col:
                with st.container(border=True):
                    page_id = item["page"]
                    favorites = st.session_state.get("favorites", set())
                    is_fav = page_id in favorites
                    star = "⭐" if is_fav else "☆"

                    h1, h2 = st.columns([6, 1])
                    h1.subheader(clean_title(item["title"]))
                    if h2.button(star, key=f"fav_{page_id}", help="Agregar/Quitar favorito", width="stretch"):
                        if page_id in favorites:
                            favorites.remove(page_id)
                        else:
                            favorites.add(page_id)
                        st.session_state["favorites"] = favorites
                        st.rerun()

                    st.caption(item["desc"])
                    st.caption(" • ".join(item["tags"]))
                    st.page_link(item["page"], label="Abrir proyecto", icon="➡️")

from __future__ import annotations

import html
from typing import Any

import pandas as pd
import streamlit as st

from database import PaperDatabase
from search_engine import ResearchSearchEngine


st.set_page_config(
    page_title="Advanced Research Search",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root { --ink: #142b3b; --muted: #687b89; --teal: #087e8b; --line: #e4ebef; }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #f5f8fa; color: var(--ink); }
    [data-testid="stSidebar"] { background: #fff; border-right: 1px solid var(--line); }
    .hero { padding: 1.7rem 0 1.2rem; }
    .eyebrow { color: var(--teal); font-size: .76rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; }
    .hero h1 { font-family: 'Manrope', sans-serif; color: var(--ink); font-size: clamp(2rem, 4vw, 3rem); line-height: 1.12; margin: .5rem 0; }
    .hero p { color: var(--muted); font-size: 1.05rem; max-width: 720px; margin: 0; }
    .result-card { background: #fff; border: 1px solid var(--line); border-radius: 14px; padding: 1.25rem 1.4rem; margin: .85rem 0; box-shadow: 0 4px 18px rgba(20,43,59,.035); }
    .result-title { color: var(--ink); font-family: 'Manrope', sans-serif; font-size: 1.12rem; font-weight: 700; line-height: 1.45; margin-bottom: .45rem; }
    .result-meta { color: var(--muted); font-size: .86rem; line-height: 1.65; }
    .result-abstract { color: #415665; font-size: .94rem; line-height: 1.7; margin: .8rem 0; }
    .score-pill { display: inline-block; background: #e7f5f3; color: #087e70; border-radius: 999px; padding: .26rem .62rem; font-size: .78rem; font-weight: 700; }
    .section-label { color: var(--ink); font-family: 'Manrope', sans-serif; font-size: 1.3rem; font-weight: 700; }
    div.stButton > button[kind="primary"] { background: var(--teal); border-color: var(--teal); }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_engine() -> ResearchSearchEngine:
    return ResearchSearchEngine(PaperDatabase())


def render_paper(paper: dict[str, Any]) -> None:
    title = html.escape(str(paper.get("title") or "Untitled paper"))
    authors = html.escape(", ".join(paper.get("authors") or []) or "Authors not listed")
    year = paper.get("year")
    year_text = str(year) if year else "Year not listed"
    abstract = html.escape(str(paper.get("abstract") or "No abstract is available for this paper."))
    doi = html.escape(str(paper.get("doi") or ""))
    url = html.escape(str(paper.get("url") or ""), quote=True)
    score = float(paper.get("score") or 0.0)
    doi_html = f' · <a href="https://doi.org/{doi}" target="_blank">DOI</a>' if doi else ""
    link_html = f' · <a href="{url}" target="_blank">Open paper ↗</a>' if url else ""
    st.markdown(
        f"""
        <article class="result-card">
          <div class="result-title">{title}</div>
          <div class="result-meta">{authors} · {year_text}{doi_html}{link_html}</div>
          <div class="result-abstract">{abstract}</div>
          <span class="score-pill">Relevance {score:.3f}</span>
        </article>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    engine = get_engine()
    with st.sidebar:
        st.markdown("## 🔎 Research Search")
        st.caption("Discover academic work with keyword, semantic, or hybrid search.")
        st.divider()
        st.markdown("### Search options")
        mode = st.radio(
            "Search method",
            ["Hybrid", "Keyword", "Semantic"],
            help="Semantic and hybrid search load the sentence-transformer model the first time you use them.",
        )
        st.markdown("### Project team")
        st.caption("Pavan Satya  ·  Yata Srinivas")
        st.divider()
        st.caption(f"Indexed papers: {engine.database.count_papers():,}")
        st.caption("Paper metadata provided by OpenAlex.")

    st.markdown(
        """
        <header class="hero">
          <div class="eyebrow">Academic discovery, made smarter</div>
          <h1>Advanced Research Search</h1>
          <p>Find the research that moves your work forward. Search by exact terms or explore ideas by meaning.</p>
        </header>
        """,
        unsafe_allow_html=True,
    )
    with st.form("research-search", clear_on_submit=False):
        query_col, button_col = st.columns([6, 1])
        with query_col:
            query = st.text_input(
                "Research query",
                placeholder="e.g. how can machine learning improve early cancer diagnosis?",
                label_visibility="collapsed",
            )
        with button_col:
            submitted = st.form_submit_button("Search", type="primary", use_container_width=True)

    if submitted:
        if not query.strip():
            st.warning("Enter a research topic or keywords to begin.")
        else:
            st.session_state.pop("search_results", None)
            try:
                with st.spinner(f"Searching OpenAlex with {mode.lower()} search…"):
                    results = engine.search(query.strip(), mode=mode.lower(), limit=50)
                st.session_state["search_results"] = results
                st.session_state["search_query"] = query.strip()
                st.session_state["search_mode"] = mode
            except Exception as exc:
                st.error(f"Search could not be completed: {exc}")

    results = st.session_state.get("search_results")
    if results is None:
        st.info("Search millions of scholarly works indexed by OpenAlex. Choose a method in the sidebar to get started.")
        return
    st.markdown(
        f'<div class="section-label">Results for “{html.escape(st.session_state.get("search_query", ""))}”</div>',
        unsafe_allow_html=True,
    )
    st.caption(f"{len(results)} papers · {st.session_state.get('search_mode', 'Hybrid')} search")
    if not results:
        st.warning("No matching papers were found. Try broader or alternative search terms.")
        return

    years = (
        pd.to_numeric(pd.Series([paper.get("year") for paper in results]), errors="coerce")
        .dropna()
        .astype(int)
        .tolist()
    )
    minimum_year, maximum_year = (min(years), max(years)) if years else (1900, 2026)
    with st.sidebar:
        st.divider()
        st.markdown("### Refine results")
        if minimum_year < maximum_year:
            year_range = st.slider(
                "Publication year",
                min_value=minimum_year,
                max_value=maximum_year,
                value=(minimum_year, maximum_year),
                key=f"publication-year-{minimum_year}-{maximum_year}",
            )
        else:
            year_range = (minimum_year, maximum_year)
            st.caption(f"Publication year: {minimum_year}")
        min_relevance = st.slider("Minimum relevance", 0.0, 1.0, 0.0, 0.01)
        sort_by = st.selectbox("Sort results", ["Relevance (high to low)", "Year (newest first)", "Year (oldest first)"])

    filtered = [
        paper for paper in results
        if (
            (paper.get("year") is not None and year_range[0] <= int(paper["year"]) <= year_range[1])
            or (paper.get("year") is None and year_range == (minimum_year, maximum_year))
        )
        and float(paper.get("score") or 0.0) >= min_relevance
    ]
    if sort_by == "Year (newest first)":
        filtered.sort(key=lambda paper: (paper.get("year") is None, -(paper.get("year") or 0)))
    elif sort_by == "Year (oldest first)":
        filtered.sort(key=lambda paper: (paper.get("year") is None, paper.get("year") or 0))
    else:
        filtered.sort(key=lambda paper: float(paper.get("score") or 0.0), reverse=True)

    if not filtered:
        st.warning("No papers match these filters. Adjust the publication year or minimum relevance.")
        return

    score_col, year_col = st.columns(2)
    score_col.metric("Papers shown", len(filtered))
    year_col.metric("Years covered", f"{min(years)}–{max(years)}" if years else "Not available")
    for paper in filtered:
        render_paper(paper)


if __name__ == "__main__":
    main()

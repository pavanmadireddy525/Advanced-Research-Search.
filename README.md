# Advanced Research Search

A responsive Streamlit application for discovering academic papers with OpenAlex metadata and keyword, semantic, or hybrid relevance ranking.

**Project team:** Pavan Satya and Yata Srinivas

## Features

- Search current scholarly records from the OpenAlex Works API.
- TF-IDF keyword relevance across paper titles and abstracts.
- Sentence Transformer semantic similarity using `all-MiniLM-L6-v2`.
- Hybrid ranking (40% keyword and 60% semantic similarity), with duplicate-free OpenAlex work IDs.
- SQLite persistence for paper metadata and result sorting/filtering by publication year and score.
- Handles missing abstracts/authors/DOIs, API errors, empty results, and lazy model loading.

Semantic and hybrid searches embed OpenAlex's query-matched candidate papers. This keeps the search grounded in real scholarly records; semantic similarity reranks the API candidates rather than searching an offline copy of all OpenAlex works.

## Requirements

- Python 3.10 or later
- Internet access for OpenAlex searches and the first-time Sentence Transformer model download

## Install and run

```powershell
cd "C:\Advanced Research Search"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

OpenAlex may be used without credentials subject to its current access policy. To use an API key, set `OPENALEX_API_KEY` in the environment before starting Streamlit. You may optionally set `OPENALEX_MAILTO` to identify your requests for polite-pool access.

```powershell
$env:OPENALEX_API_KEY = "your-openalex-api-key"
$env:OPENALEX_MAILTO = "you@example.org"
streamlit run app.py
```

The SQLite database is created at `data\papers.sqlite3` and populated with papers returned by actual OpenAlex searches. The semantic model is downloaded and cached by Sentence Transformers on its first use.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Project layout

```text
app.py                     Streamlit dashboard
database.py                SQLite storage and paper persistence
search_engine.py           OpenAlex-backed search orchestration
keyword_search.py          TF-IDF keyword matching
semantic_search.py         Sentence Transformer similarity
hybrid_search.py           Combined relevance scoring
ranking.py                 Result ordering
models\paper.py            Paper data model
utils\openalex.py          OpenAlex API client and response normalization
data\                      Local SQLite database
tests\                     Focused unit tests
```

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterable, Iterator

from models.paper import Paper


class PaperDatabase:
    def __init__(self, database_path: str | Path | None = None) -> None:
        project_root = Path(__file__).resolve().parent
        self.database_path = Path(database_path) if database_path else project_root / "data" / "papers.sqlite3"
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS papers (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    authors TEXT NOT NULL DEFAULT '[]',
                    abstract TEXT NOT NULL DEFAULT '',
                    year INTEGER,
                    doi TEXT,
                    url TEXT,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute("CREATE INDEX IF NOT EXISTS idx_papers_year ON papers(year)")

    def upsert_papers(self, papers: Iterable[Paper]) -> None:
        rows = [
            (
                paper.id,
                paper.title,
                json.dumps(paper.authors, ensure_ascii=False),
                paper.abstract,
                paper.year,
                paper.doi,
                paper.url,
            )
            for paper in papers
        ]
        if not rows:
            return
        with self._connect() as connection:
            connection.executemany(
                """
                INSERT INTO papers (id, title, authors, abstract, year, doi, url)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    authors = excluded.authors,
                    abstract = excluded.abstract,
                    year = excluded.year,
                    doi = excluded.doi,
                    url = excluded.url,
                    updated_at = CURRENT_TIMESTAMP
                """,
                rows,
            )

    def get_papers(self, paper_ids: Iterable[str]) -> list[dict[str, Any]]:
        ids = list(dict.fromkeys(paper_ids))
        if not ids:
            return []
        placeholders = ",".join("?" for _ in ids)
        with self._connect() as connection:
            rows = connection.execute(
                f"SELECT id, title, authors, abstract, year, doi, url FROM papers WHERE id IN ({placeholders})",
                ids,
            ).fetchall()
        by_id = {row["id"]: self._row_to_dict(row) for row in rows}
        return [by_id[paper_id] for paper_id in ids if paper_id in by_id]

    def count_papers(self) -> int:
        with self._connect() as connection:
            row = connection.execute("SELECT COUNT(*) AS count FROM papers").fetchone()
        return int(row["count"])

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "title": row["title"],
            "authors": json.loads(row["authors"]),
            "abstract": row["abstract"],
            "year": row["year"],
            "doi": row["doi"],
            "url": row["url"],
        }

from __future__ import annotations

from typing import Any, Literal

from database import PaperDatabase
from hybrid_search import hybrid_search
from ranking import rank_papers
from keyword_search import keyword_search
from semantic_search import SemanticSearcher
from utils.openalex import OpenAlexClient

SearchMode = Literal["keyword", "semantic", "hybrid"]


class ResearchSearchEngine:
    def __init__(
        self,
        database: PaperDatabase | None = None,
        openalex_client: OpenAlexClient | None = None,
        semantic_searcher: SemanticSearcher | None = None,
    ) -> None:
        self.database = database or PaperDatabase()
        self.openalex_client = openalex_client or OpenAlexClient()
        self.semantic_searcher = semantic_searcher or SemanticSearcher()

    def search(self, query: str, mode: SearchMode = "hybrid", limit: int = 50) -> list[dict[str, Any]]:
        normalized_query = query.strip()
        if not normalized_query:
            raise ValueError("Search query cannot be empty.")
        if mode not in ("keyword", "semantic", "hybrid"):
            raise ValueError(f"Unsupported search mode: {mode}")
        if limit < 1:
            raise ValueError("Result limit must be at least 1.")

        fetched_papers = self.openalex_client.search(normalized_query, per_page=limit)
        if not fetched_papers:
            return []
        self.database.upsert_papers(fetched_papers)
        papers = self.database.get_papers(paper.id for paper in fetched_papers)

        if mode == "keyword":
            ranked = keyword_search(normalized_query, papers)
        elif mode == "semantic":
            semantic_scores = self.semantic_searcher.score(normalized_query, papers)
            ranked = [
                {**paper, "score": score, "keyword_score": 0.0, "semantic_score": score}
                for paper, score in zip(papers, semantic_scores)
            ]
        else:
            ranked = hybrid_search(normalized_query, papers, self.semantic_searcher)
        return rank_papers(ranked, limit=limit)

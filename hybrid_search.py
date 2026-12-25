from __future__ import annotations

from typing import Any, Mapping, Sequence

from keyword_search import keyword_search
from semantic_search import SemanticSearcher

KEYWORD_WEIGHT = 0.4
SEMANTIC_WEIGHT = 0.6


def hybrid_search(
    query: str,
    papers: Sequence[Mapping[str, Any]],
    semantic_searcher: SemanticSearcher,
) -> list[dict[str, Any]]:
    if not papers:
        return []
    keyword_results = keyword_search(query, papers)
    semantic_scores = semantic_searcher.score(query, papers)
    if len(semantic_scores) != len(keyword_results):
        raise RuntimeError("Keyword and semantic searches returned different numbers of results.")
    combined: list[dict[str, Any]] = []
    for keyword_result, semantic_score in zip(keyword_results, semantic_scores):
        keyword_score = float(keyword_result["keyword_score"])
        combined_score = KEYWORD_WEIGHT * keyword_score + SEMANTIC_WEIGHT * semantic_score
        combined.append(
            {
                **keyword_result,
                "score": combined_score,
                "keyword_score": keyword_score,
                "semantic_score": semantic_score,
            }
        )
    return combined

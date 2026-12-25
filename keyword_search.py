from __future__ import annotations

from typing import Any, Mapping, Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def keyword_search(query: str, papers: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    if not papers:
        return []
    documents = [
        f"{paper.get('title') or ''} {paper.get('title') or ''} {paper.get('abstract') or ''}"
        for paper in papers
    ]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    try:
        matrix = vectorizer.fit_transform([query, *documents])
    except ValueError:
        return [{**paper, "score": 0.0, "keyword_score": 0.0} for paper in papers]
    scores = cosine_similarity(matrix[0:1], matrix[1:]).ravel()
    return [
        {**paper, "score": float(score), "keyword_score": float(score)}
        for paper, score in zip(papers, scores)
    ]

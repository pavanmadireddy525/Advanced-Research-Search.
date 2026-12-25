from __future__ import annotations

from typing import Any, Mapping, Sequence

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class SemanticSearcher:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
        self.model_name = model_name
        self._model: Any | None = None

    def _load_model(self) -> Any:
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as exc:
                raise RuntimeError(
                    "Semantic search requires sentence-transformers. Install dependencies with "
                    "`pip install -r requirements.txt`."
                ) from exc
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def score(self, query: str, papers: Sequence[Mapping[str, Any]]) -> list[float]:
        if not papers:
            return []
        texts = [
            f"{paper.get('title') or ''}. {paper.get('abstract') or ''}".strip()
            for paper in papers
        ]
        model = self._load_model()
        embeddings = np.asarray(
            model.encode(
                [query, *texts],
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
        )
        if embeddings.ndim != 2 or embeddings.shape[0] != len(texts) + 1:
            raise RuntimeError("The sentence-transformer returned an unexpected number of embeddings.")
        scores = cosine_similarity(embeddings[0:1], embeddings[1:]).ravel()
        if not np.isfinite(scores).all():
            raise RuntimeError("The sentence-transformer returned invalid similarity scores.")
        return [float(np.clip(score, 0.0, 1.0)) for score in scores]

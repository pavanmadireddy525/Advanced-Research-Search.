from __future__ import annotations

from typing import Any, Mapping, Sequence


def rank_papers(
    papers: Sequence[Mapping[str, Any]],
    limit: int | None = None,
) -> list[dict[str, Any]]:
    ranked = [dict(paper) for paper in papers]
    ranked.sort(key=lambda paper: float(paper.get("score") or 0.0), reverse=True)
    return ranked[:limit] if limit is not None else ranked

"""Rank cutoffs and NDCG shared by cross-validation.

``cutoff_k`` is the rule in ``notebooks/solution.ipynb`` ``ranking_at``:
``max(1, round(n * fraction))``. The round is Python's (half to even),
not ``numpy.round``. NDCG uses that same ``k`` and the same stable score
order as precision, so both metrics see the same top of the list.

Graded gain is ``2**rel - 1`` with ``rel`` in ``{0, 1}``. The discount at
1-based rank ``i`` is ``log2(i + 1)``. IDCG is the DCG of the ideal order
of that same array, truncated to ``k``. If IDCG is 0, NDCG is 0.
"""

from __future__ import annotations

import numpy as np


def cutoff_k(n: int, fraction: float) -> int:
    """Rows kept at this fraction of the list. Same rule as the notebook."""
    return max(1, int(round(float(n) * float(fraction))))


def rank_order(y_score: np.ndarray) -> np.ndarray:
    """Highest score first. Ties keep the original order (stable mergesort)."""
    return np.argsort(-np.asarray(y_score, dtype=float), kind="mergesort")


def _dcg(relevance: np.ndarray) -> float:
    relevance = np.asarray(relevance, dtype=float)
    if relevance.size == 0:
        return 0.0
    gains = np.power(2.0, relevance) - 1.0
    positions = np.arange(1, relevance.size + 1, dtype=float)
    return float(np.sum(gains / np.log2(positions + 1.0)))


def ndcg_at(y_true: np.ndarray, y_score: np.ndarray, fraction: float) -> float:
    """NDCG at the notebook cutoff for this fraction.

    Hand check, fraction 1 on three rows, score order relevance ``[0, 0, 1]``:
    DCG = ``1/log2(4) = 1/2``. Ideal order ``[1, 0, 0]`` has IDCG = 1.
    NDCG = ``1/2``.
    """
    relevance = np.asarray(y_true, dtype=float)
    scores = np.asarray(y_score, dtype=float)
    if relevance.size == 0:
        return 0.0
    if scores.shape[0] != relevance.shape[0]:
        raise ValueError("y_true and y_score must have the same length.")
    k = cutoff_k(int(relevance.size), fraction)
    dcg = _dcg(relevance[rank_order(scores)][:k])
    ideal = np.sort(relevance)[::-1][:k]
    idcg = _dcg(ideal)
    if idcg == 0.0:
        return 0.0
    return dcg / idcg

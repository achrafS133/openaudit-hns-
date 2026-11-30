"""Contributions for the head of submission.csv.

Score and rank are copied from the submission frame. Signal contributions
come from ``agent.explain.contributions`` and the frozen logistic parameters.
This module does not fit a model.
"""

from __future__ import annotations

import pandas as pd

from agent.explain import contributions
from src.model import NUMERIC


def explain_ranked_head(
    submission: pd.DataFrame,
    features: pd.DataFrame,
    params: dict,
    limit: int = 10,
) -> list[dict]:
    """Explain the first ``limit`` ranks. Missing features raise; nothing is invented."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer.")
    for column in ("sample_id", "score", "rank"):
        if column not in submission.columns:
            raise ValueError(f"Missing column(s): {column} in submission.csv.")
    feature_columns = ["sample_id", "segment", *NUMERIC]
    missing = [column for column in feature_columns if column not in features.columns]
    if missing:
        raise ValueError(f"Missing column(s): {', '.join(missing)} in the feature frame.")
    ranked = submission.sort_values(["rank", "sample_id"]).head(limit)
    indexed = features.drop_duplicates("sample_id").set_index("sample_id")
    rows: list[dict] = []
    for record in ranked.itertuples(index=False):
        sample_id = record.sample_id
        if sample_id not in indexed.index:
            raise ValueError(
                f"sample_id {sample_id} is not in the feature frame. No value is invented."
            )
        feature = indexed.loc[sample_id]
        payload = {
            "sample_id": str(sample_id),
            "segment": str(feature["segment"]),
        }
        for column in NUMERIC:
            payload[column] = float(feature[column])
        item = {
            "sample_id": str(sample_id),
            "score": float(record.score),
            "rank": int(record.rank),
            "contributions": contributions(payload, params),
        }
        if "prediction" in submission.columns:
            item["prediction"] = str(record.prediction)
        rows.append(item)
    return rows

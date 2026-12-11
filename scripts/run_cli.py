"""CLI: temporal check on the train file, then the top audits on the evaluation file.

The official evaluation file has no target. No metric is computed on it.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import classification_report

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.model import (
    fit_calibrated_logistic,
    load_shift_tables,
    missing_official_message,
    predict_labels,
    predict_scores,
    rank_scores,
)

TEST_DAYS_SHARE = 0.2  # derniers 20 % des jours = futur simulé


def temporal_split(train: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Past / future by whole days, without mixing a day across the cut."""
    days = sorted(pd.to_datetime(train["observation_date"]).dt.normalize().unique())
    cut = days[int(len(days) * (1 - TEST_DAYS_SHARE))]
    dates = pd.to_datetime(train["observation_date"]).dt.normalize()
    return train[dates < cut].copy(), train[dates >= cut].copy()


def main() -> None:
    message = missing_official_message()
    if message:
        raise FileNotFoundError(message)
    train, evaluation = load_shift_tables()

    past, future = temporal_split(train)
    model_val = fit_calibrated_logistic(past)
    pred_val = predict_labels(predict_scores(model_val, future))
    print(f"=== ML (validation temporelle : {len(past)} passé / {len(future)} futur) ===")
    print(
        classification_report(
            future["target"],
            pred_val,
            labels=["yes", "no"],
            zero_division=0,
        )
    )

    model = fit_calibrated_logistic(train)
    scores = predict_scores(model, evaluation)
    top = rank_scores(evaluation["sample_id"], scores).head(10)
    segments = evaluation[["sample_id", "segment"]]
    top = top.merge(segments, on="sample_id", how="left")
    print("\n=== Top 10 audits (évaluation, sans target) ===")
    for row in top.itertuples(index=False):
        print(f"{row.sample_id} {row.segment} score={row.score} -> {row.prediction}")


if __name__ == "__main__":
    main()

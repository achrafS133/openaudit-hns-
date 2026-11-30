"""Day-blocked CV metrics (train only; never on evaluation labels)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import TimeSeriesSplit

from src.config import N_SPLITS, PREFERRED_MODEL, RANK_FRACTIONS
from src.ranking import cutoff_k, ndcg_at, rank_order


def chronological_folds(dates: pd.Series, n_splits: int = N_SPLITS):
    """TimeSeriesSplit on calendar days, so one day is never cut in two."""
    order = np.argsort(dates.to_numpy(), kind="mergesort")
    ordered = dates.to_numpy()[order]
    unique_days, day_codes = np.unique(ordered, return_inverse=True)
    splitter = TimeSeriesSplit(n_splits=n_splits)
    day_index = np.arange(len(unique_days)).reshape(-1, 1)
    for fold, (train_days, test_days) in enumerate(splitter.split(day_index), start=1):
        train_idx = np.sort(order[np.isin(day_codes, train_days)])
        test_idx = np.sort(order[np.isin(day_codes, test_days)])
        train_end = dates.to_numpy()[train_idx].max()
        test_start = dates.to_numpy()[test_idx].min()
        if test_start <= train_end:
            raise RuntimeError("A test day is not strictly after the training window.")
        yield fold, train_idx, test_idx


def ranking_at(y_true: np.ndarray, y_score: np.ndarray, fraction: float) -> dict[str, float]:
    y_true = np.asarray(y_true)
    k = cutoff_k(len(y_true), fraction)
    order = rank_order(y_score)
    hits = float(y_true[order[:k]].sum())
    precision = hits / k
    positives = float(y_true.sum())
    prevalence = float(y_true.mean())
    percent = int(round(fraction * 100))
    return {
        f"precision@{percent}": precision,
        f"recall@{percent}": hits / positives if positives else np.nan,
        f"lift@{percent}": precision / prevalence if prevalence else np.nan,
    }


def metrics_at_k(y_true: np.ndarray, y_score: np.ndarray, k: int) -> dict[str, float]:
    """Absolute top-k ranking metrics on a labeled fold."""
    y_true = np.asarray(y_true)
    n = len(y_true)
    k = max(1, min(int(k), n))
    order = rank_order(y_score)
    hits = float(y_true[order[:k]].sum())
    precision = hits / k
    positives = float(y_true.sum())
    prevalence = float(y_true.mean()) if n else np.nan
    return {
        f"precision@k{k}": precision,
        f"recall@k{k}": hits / positives if positives else np.nan,
        f"lift@k{k}": precision / prevalence if prevalence else np.nan,
    }


def evaluate_scores(y_true: np.ndarray, y_score: np.ndarray, *, top_k: int | None = 15) -> dict[str, float]:
    metrics: dict[str, float] = {}
    if len(np.unique(y_true)) < 2:
        metrics["roc_auc"] = np.nan
        metrics["pr_auc"] = np.nan
    else:
        metrics["roc_auc"] = float(roc_auc_score(y_true, y_score))
        metrics["pr_auc"] = float(average_precision_score(y_true, y_score))
    metrics["brier"] = float(brier_score_loss(y_true, y_score))
    for fraction in RANK_FRACTIONS:
        metrics.update(ranking_at(y_true, y_score, fraction))
    for fraction in RANK_FRACTIONS:
        percent = int(round(fraction * 100))
        metrics[f"ndcg@{percent}"] = ndcg_at(y_true, y_score, fraction)
    if top_k is not None:
        metrics.update(metrics_at_k(y_true, y_score, top_k))
    return metrics


def cross_validate_models(
    models: dict[str, object],
    features: pd.DataFrame,
    target: np.ndarray,
    meta: pd.DataFrame,
    dates: pd.Series,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    metric_rows: list[dict[str, object]] = []
    oof_parts: list[pd.DataFrame] = []
    for name, estimator in models.items():
        for fold, train_idx, test_idx in chronological_folds(dates):
            model = clone(estimator)
            model.fit(features.iloc[train_idx], target[train_idx])
            proba = model.predict_proba(features.iloc[test_idx])[:, 1]
            row = evaluate_scores(target[test_idx], proba)
            row.update(
                {
                    "model": name,
                    "fold": fold,
                    "n_train": int(len(train_idx)),
                    "n_test": int(len(test_idx)),
                }
            )
            metric_rows.append(row)
            part = meta.iloc[test_idx].copy()
            part["model"] = name
            part["fold"] = fold
            part["y"] = target[test_idx]
            part["score"] = proba
            oof_parts.append(part)
    return pd.DataFrame(metric_rows), pd.concat(oof_parts, ignore_index=True)


def metric_columns(frame: pd.DataFrame) -> list[str]:
    return [column for column in frame.columns if column not in {"model", "fold", "n_train", "n_test"}]


def summarize_folds(fold_metrics: pd.DataFrame) -> pd.DataFrame:
    columns = metric_columns(fold_metrics)
    summary = fold_metrics.groupby("model")[columns].agg(["mean", "std"])
    order = [
        name
        for name in (
            "dummy",
            "rule_baseline",
            PREFERRED_MODEL,
            "hist_gradient_boosting",
        )
        if name in summary.index
    ]
    return summary.reindex(order)
"""Audit capacity from pooled out-of-fold scores.

``reports/oof_predictions.csv`` holds out-of-fold scores on the training file
for the retained model. A training shift with no row is absent because
``TimeSeriesSplit`` does not score the earliest training days. This module
does not read the evaluation file.

An audit count maps to a percent of shifts by dividing by the number of rows
in that file (the denominator). Precision, recall, and lift use the same
cutoff and the same score order as precision@K. The random-audit baseline is
prevalence for precision, the requested fraction of shifts (capped at 1) for
recall, and 1 for lift.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.ranking import cutoff_k, rank_order

OOF_NAME = "oof_predictions.csv"


def load_oof(path: Path) -> pd.DataFrame:
    """Read the OOF file. Raise a clear error when it is missing."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(
            f"{OOF_NAME} est absent. Lancez python scripts/export_cv.py. "
            "Aucune capacité n'est inventée."
        )
    frame = pd.read_csv(file_path)
    missing = [column for column in ("score", "y") if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing column(s): {', '.join(missing)} in {file_path.name}.")
    return frame


def oof_denominator(frame: pd.DataFrame) -> int:
    """Number of scored shifts. This is the capacity denominator."""
    return int(len(frame))


def capacity_at(frame: pd.DataFrame, percent: float) -> dict[str, float]:
    """Precision, recall, and lift if the top ``percent`` of pooled OOF shifts is audited.

    ``percent`` is a fraction of the rows (0.10 means 10%). The random baseline
    uses that requested fraction, capped at 1, not the rounded cutoff.
    """
    requested = float(percent)
    if not np.isfinite(requested) or requested < 0.0:
        raise ValueError("percent must be a finite number greater than or equal to 0.")
    y_true = np.asarray(frame["y"], dtype=float)
    y_score = np.asarray(frame["score"], dtype=float)
    n = int(y_true.size)
    if n == 0:
        raise ValueError("The OOF frame has no shifts, so the capacity denominator is 0.")
    used = min(requested, 1.0)
    positives = float(y_true.sum())
    prevalence = float(y_true.mean())
    if used == 0.0:
        k = 0
        precision = float("nan")
        recall = 0.0 if positives else float("nan")
        lift = float("nan")
    else:
        k = cutoff_k(n, used)
        hits = float(y_true[rank_order(y_score)][:k].sum())
        precision = hits / k
        recall = hits / positives if positives else float("nan")
        lift = precision / prevalence if prevalence else float("nan")
    return {
        "n": float(n),
        "k": float(k),
        "percent": used,
        "precision": float(precision),
        "recall": float(recall),
        "lift": float(lift),
        "baseline_precision": prevalence,
        "baseline_recall": used,
        "baseline_lift": 1.0,
    }


def metrics_for_audit_count(frame: pd.DataFrame, audits: int) -> dict[str, float]:
    """Map ``audits`` to ``audits / n`` of the OOF rows, then return ``capacity_at``.

    ``n`` is ``oof_denominator``. The count is capped at ``n``.
    """
    if isinstance(audits, bool) or not isinstance(audits, (int, np.integer)):
        raise ValueError("audits must be a non-negative integer.")
    count = int(audits)
    if count < 0:
        raise ValueError("audits must be a non-negative integer.")
    n = oof_denominator(frame)
    if n <= 0:
        raise ValueError("The OOF frame has no shifts, so the capacity denominator is 0.")
    capped = min(count, n)
    point = capacity_at(frame, capped / n)
    point["audits"] = float(capped)
    point["denominator"] = float(n)
    return point


def capacity_curve(frame: pd.DataFrame) -> pd.DataFrame:
    """One row per audit count from 1 through ``n``. Each row matches ``capacity_at``."""
    n = oof_denominator(frame)
    if n <= 0:
        raise ValueError("The OOF frame has no shifts, so the capacity denominator is 0.")
    y_true = np.asarray(frame["y"], dtype=float)
    ordered = y_true[rank_order(np.asarray(frame["score"], dtype=float))]
    cumulative = np.cumsum(ordered)
    positives = float(y_true.sum())
    prevalence = float(y_true.mean())
    counts = np.arange(1, n + 1)
    hits = cumulative
    precision = hits / counts
    recall = hits / positives if positives else np.full(n, np.nan)
    lift = precision / prevalence if prevalence else np.full(n, np.nan)
    percent = counts / n
    return pd.DataFrame(
        {
            "audits": counts.astype(float),
            "denominator": float(n),
            "n": float(n),
            "k": counts.astype(float),
            "percent": percent,
            "precision": precision,
            "recall": recall,
            "lift": lift,
            "baseline_precision": prevalence,
            "baseline_recall": percent,
            "baseline_lift": 1.0,
        }
    )

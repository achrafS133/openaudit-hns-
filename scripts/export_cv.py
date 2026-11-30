"""Export day-blocked CV metrics and out-of-fold scores for the training file.

Uses the same src.model functions as solution.ipynb. Does not read the
evaluation file for metrics and does not rewrite cv_metrics.csv or submission.csv.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.model import (
    CATEGORICAL,
    NUMERIC,
    PREFERRED_MODEL,
    build_models,
    cross_validate_models,
    notebook_order,
    project_root,
    summarize_folds,
)

FLAT_COLUMNS = ["model", "metric", "mean", "std"]
OOF_COLUMNS = ["fold", "sample_id", "segment", "score", "y"]


def flatten_summary(summary: pd.DataFrame) -> pd.DataFrame:
    """One row per model and metric. NDCG rows are appended after the others."""
    metrics = list(dict.fromkeys(summary.columns.get_level_values(0)))
    ndcg_metrics = [metric for metric in metrics if str(metric).startswith("ndcg@")]
    base_metrics = [metric for metric in metrics if metric not in ndcg_metrics]
    rows: list[dict[str, object]] = []
    for metric_group in (base_metrics, ndcg_metrics):
        for model in summary.index:
            for metric in metric_group:
                rows.append(
                    {
                        "model": model,
                        "metric": metric,
                        "mean": float(summary.loc[model, (metric, "mean")]),
                        "std": float(summary.loc[model, (metric, "std")]),
                    }
                )
    return pd.DataFrame(rows, columns=FLAT_COLUMNS)


def stored_summary(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, header=[0, 1], index_col=0)


def metric_differences(fresh: pd.DataFrame, stored: pd.DataFrame) -> list[str]:
    """Compare values after the same 4-decimal rounding used to write cv_metrics.csv."""
    lines: list[str] = []
    fresh_rounded = fresh.round(4)
    for model in stored.index:
        for metric, stat in stored.columns:
            fresh_value = float(fresh_rounded.loc[model, (metric, stat)])
            stored_value = float(stored.loc[model, (metric, stat)])
            if not np.isclose(fresh_value, stored_value, rtol=0.0, atol=5e-5):
                lines.append(
                    f"{model} {metric} {stat}: export {fresh_value:.4f} "
                    f"versus cv_metrics.csv {stored_value:.4f} "
                    f"(difference {fresh_value - stored_value:+.4f})"
                )
    return lines


def export_cv(root: Path | None = None) -> list[str]:
    root = root or project_root()
    train = notebook_order(pd.read_csv(root / "data" / "energy_shifts_train.csv"))
    if "target" not in train.columns:
        raise ValueError("Training CSV must contain target. Do not point this at the evaluation file.")
    target = (train["target"].astype(str).str.strip().str.lower() == "yes").astype(int).to_numpy()
    meta = train[["sample_id", "observation_date", "segment", *NUMERIC]].copy()
    features = train[NUMERIC + CATEGORICAL]
    fold_metrics, oof = cross_validate_models(
        build_models(NUMERIC),
        features,
        target,
        meta,
        train["observation_date"],
    )
    summary = summarize_folds(fold_metrics)
    reports = root / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    flatten_summary(summary).to_csv(reports / "cv_metrics_flat.csv", index=False, lineterminator="\n")
    retained = oof.loc[oof["model"] == PREFERRED_MODEL, OOF_COLUMNS].copy()
    retained["y"] = retained["y"].astype(int)
    retained.to_csv(reports / "oof_predictions.csv", index=False, lineterminator="\n")
    return metric_differences(summary, stored_summary(root / "cv_metrics.csv"))


def main() -> int:
    differences = export_cv()
    if differences:
        print("cv_metrics.csv was not rewritten. Rounded differences:")
        for line in differences:
            print(line)
        return 1
    print("Flat CV means and stds match cv_metrics.csv at 4 decimals.")
    print("Wrote reports/cv_metrics_flat.csv and reports/oof_predictions.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())

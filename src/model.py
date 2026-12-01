"""Calibrated logistic regression and challengers (see docs/product/SPEC.md).

Scores are probabilities of ``yes`` in ``[0, 1]``. ``prediction`` is ``yes`` iff ``score >= 0.5``.
Loaders reject non-numeric cells; the sklearn pipeline imputes NaN and ignores unknown segments.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.config import (
    N_SPLITS,
    OFFICIAL_FILES,
    PREFERRED_MODEL,
    RANDOM_STATE,
    RANK_FRACTIONS,
    THRESHOLD,
    project_root,
)
from src.features import CATEGORICAL, FEATURES, NUMERIC, make_preprocessor
from src.data_loader import (
    DegradedLoadResult,
    binary_target,
    degraded_warnings,
    load_shift_tables,
    missing_official_files,
    missing_official_message,
    notebook_order,
    require_columns,
    require_numeric_features,
    wrap_degraded,
)
from src.evaluate import (
    chronological_folds,
    cross_validate_models,
    evaluate_scores,
    metric_columns,
    metrics_at_k,
    ranking_at,
    summarize_folds,
)
# Backward-compatible re-exports
__all__ = [
    "NUMERIC",
    "CATEGORICAL",
    "FEATURES",
    "OFFICIAL_FILES",
    "RANDOM_STATE",
    "N_SPLITS",
    "RANK_FRACTIONS",
    "THRESHOLD",
    "PREFERRED_MODEL",
    "DegradedLoadResult",
    "RuleBaselineClassifier",
    "build_models",
    "chronological_folds",
    "cross_validate_models",
    "evaluate_scores",
    "metric_columns",
    "summarize_folds",
    "notebook_order",
    "binary_target",
    "fit_calibrated_logistic",
    "require_columns",
    "require_numeric_features",
    "degraded_warnings",
    "wrap_degraded",
    "predict_scores",
    "predict_labels",
    "rank_scores",
    "project_root",
    "missing_official_files",
    "missing_official_message",
    "load_shift_tables",
    "make_preprocessor",
    "ranking_at",
    "metrics_at_k",
]


class RuleBaselineClassifier(BaseEstimator, ClassifierMixin):
    """Heuristic rank score: consumption_gap + idle_time (train min-max per fit).

    Heuristic to validate with SOUBAI Zakaria; CV comparison only.
    """

    def fit(self, X, y=None):
        frame = X if isinstance(X, pd.DataFrame) else pd.DataFrame(X, columns=NUMERIC + CATEGORICAL)
        raw = pd.to_numeric(frame["consumption_gap_pct"], errors="coerce").fillna(0.0)
        raw = raw + pd.to_numeric(frame["idle_time_pct"], errors="coerce").fillna(0.0)
        self.min_ = float(raw.min())
        high = float(raw.max())
        self.max_ = high if high > self.min_ else self.min_ + 1.0
        return self

    def predict_proba(self, X):
        frame = X if isinstance(X, pd.DataFrame) else pd.DataFrame(X, columns=NUMERIC + CATEGORICAL)
        raw = pd.to_numeric(frame["consumption_gap_pct"], errors="coerce").fillna(0.0)
        raw = raw + pd.to_numeric(frame["idle_time_pct"], errors="coerce").fillna(0.0)
        scaled = (raw.astype(float) - self.min_) / (self.max_ - self.min_)
        pos = np.clip(scaled.to_numpy(), 0.0, 1.0)
        return np.column_stack([1.0 - pos, pos])


def make_logistic(numeric: list[str]) -> Pipeline:
    return Pipeline(
        steps=[
            ("prep", make_preprocessor(numeric)),
            (
                "clf",
                LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
            ),
        ]
    )


def make_calibrated_logistic(numeric: list[str] | None = None) -> CalibratedClassifierCV:
    columns = list(NUMERIC if numeric is None else numeric)
    return CalibratedClassifierCV(
        estimator=make_logistic(columns),
        method="sigmoid",
        cv=3,
        ensemble=False,
    )


def make_boosting(numeric: list[str]) -> Pipeline:
    return Pipeline(
        steps=[
            ("prep", make_preprocessor(numeric)),
            (
                "clf",
                HistGradientBoostingClassifier(
                    max_depth=3,
                    learning_rate=0.08,
                    max_iter=150,
                    l2_regularization=1.0,
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )


def make_dummy(numeric: list[str]) -> Pipeline:
    return Pipeline(
        steps=[
            ("prep", make_preprocessor(numeric)),
            ("clf", DummyClassifier(strategy="prior", random_state=RANDOM_STATE)),
        ]
    )


def build_models(numeric: list[str] | None = None) -> dict[str, object]:
    columns = list(NUMERIC if numeric is None else numeric)
    return {
        "dummy": make_dummy(columns),
        "rule_baseline": RuleBaselineClassifier(),
        PREFERRED_MODEL: make_calibrated_logistic(columns),
        "hist_gradient_boosting": make_boosting(columns),
    }


def fit_calibrated_logistic(train: pd.DataFrame, numeric: list[str] | None = None) -> CalibratedClassifierCV:
    columns = list(NUMERIC if numeric is None else numeric)
    ordered = notebook_order(train)
    model = make_calibrated_logistic(columns)
    model.fit(ordered[columns + CATEGORICAL], binary_target(ordered))
    return model


def predict_scores(model, frame: pd.DataFrame, numeric: list[str] | None = None) -> np.ndarray:
    columns = list(NUMERIC if numeric is None else numeric)
    require_columns(frame, columns + CATEGORICAL, "model frame")
    scores = np.asarray(model.predict_proba(frame[columns + CATEGORICAL])[:, 1], dtype=float)
    return scores


def predict_labels(scores: np.ndarray, threshold: float = THRESHOLD) -> np.ndarray:
    return np.where(np.asarray(scores) >= threshold, "yes", "no")


def rank_scores(sample_ids: pd.Series, scores: np.ndarray) -> pd.DataFrame:
    ranked = pd.DataFrame({"sample_id": sample_ids.to_numpy(), "score": np.asarray(scores, dtype=float)})
    ranked = ranked.sort_values(["score", "sample_id"], ascending=[False, True])
    ranked["rank"] = np.arange(1, len(ranked) + 1)
    ranked["prediction"] = predict_labels(ranked["score"].to_numpy())
    return ranked.sort_values("rank").reset_index(drop=True)
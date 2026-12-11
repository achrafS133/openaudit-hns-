"""Deprecated.

The scoring model used by the app, the CLI, and the agent is src.model
(calibrated logistic regression from the notebook). This module keeps the old
uncalibrated baseline. app.py and scripts/run_cli.py do not import it.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, precision_recall_fscore_support
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

FEATURES_NUM = ["consumption_gap_pct", "idle_time_pct", "load_variability_pct"]
FEATURES_CAT = ["segment"]
TARGET = "target"
POSITIVE = "yes"


@dataclass
class AuditRow:
    sample_id: str
    segment: str
    risk_score: float
    prediction: str
    method: str


def load_tables(data_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    from src.config import eval_csv_path, train_csv_path

    root = data_dir.parent if data_dir.name == "data" else data_dir
    train = pd.read_csv(train_csv_path(root))
    evaluation = pd.read_csv(eval_csv_path(root))
    return train, evaluation


def baseline_predict(df: pd.DataFrame) -> pd.Series:
    """Simple interpretable rules — human can challenge each flag."""
    gap = df["consumption_gap_pct"]
    idle = df["idle_time_pct"]
    load_var = df["load_variability_pct"]
    high = (gap >= 55) | ((gap >= 40) & (idle >= 45)) | ((load_var >= 55) & (gap >= 35))
    return pd.Series(np_where_label(high), index=df.index)


def np_where_label(mask: pd.Series) -> list[str]:
    return [POSITIVE if bool(x) else "no" for x in mask]


def risk_score_from_proba(proba_yes: float) -> float:
    return round(proba_yes * 100, 1)


def build_ml_pipeline() -> Pipeline:
    preprocess = ColumnTransformer(
        transformers=[
            ("num", "passthrough", FEATURES_NUM),
            ("cat", OneHotEncoder(handle_unknown="ignore"), FEATURES_CAT),
        ]
    )
    clf = LogisticRegression(max_iter=500, class_weight="balanced", random_state=42)
    return Pipeline(steps=[("prep", preprocess), ("clf", clf)])


def fit_ml(train: pd.DataFrame) -> Pipeline:
    pipe = build_ml_pipeline()
    y = (train[TARGET] == POSITIVE).astype(int)
    pipe.fit(train[FEATURES_NUM + FEATURES_CAT], y)
    return pipe


def predict_ml(pipe: Pipeline, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    proba = pipe.predict_proba(df[FEATURES_NUM + FEATURES_CAT])[:, 1]
    pred = pd.Series([POSITIVE if p >= 0.5 else "no" for p in proba], index=df.index)
    scores = pd.Series([risk_score_from_proba(p) for p in proba], index=df.index)
    return pred, scores


def metrics(y_true: pd.Series, y_pred: pd.Series) -> dict[str, float]:
    labels = [POSITIVE, "no"]
    p, r, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )
    return {
        "precision_yes": float(p[0]),
        "recall_yes": float(r[0]),
        "f1_yes": float(f1[0]),
        "report": classification_report(y_true, y_pred, labels=labels, zero_division=0),
    }


def top_audit_list(
    df: pd.DataFrame,
    scores: pd.Series,
    predictions: pd.Series,
    method: str,
    top_n: int = 15,
) -> list[AuditRow]:
    work = df.copy()
    work["risk_score"] = scores
    work["prediction"] = predictions
    flagged = work[work["prediction"] == POSITIVE].sort_values("risk_score", ascending=False)
    if flagged.empty:
        flagged = work.sort_values("risk_score", ascending=False)
    rows: list[AuditRow] = []
    for _, row in flagged.head(top_n).iterrows():
        rows.append(
            AuditRow(
                sample_id=str(row["sample_id"]),
                segment=str(row["segment"]),
                risk_score=float(row["risk_score"]),
                prediction=str(row["prediction"]),
                method=method,
            )
        )
    return rows
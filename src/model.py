"""Calibrated logistic regression copied from solution.ipynb.

One implementation for the app, the CLI, the agent, and the CV export.
Scores are probabilities of ``yes`` in ``[0, 1]``, not probabilities times 100.
``prediction`` is ``yes`` if and only if ``score >= 0.5``.

Loaders (``agent/data.py`` and ``app.py``) reject a non-numeric feature cell
and name the sample, the column, the value, and the file. This estimator does
not: ``SimpleImputer(strategy="median")`` fills a missing numeric value, and
``OneHotEncoder(handle_unknown="ignore")`` accepts an unknown segment. A frame
that bypasses the loader still receives a probability in ``[0, 1]``.

The interaction ``gap_x_idle`` was tested in the notebook and dropped. It is
not a feature here. ``random_state`` is 42. There is no ``class_weight``.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.ranking import cutoff_k, ndcg_at, rank_order

RANDOM_STATE = 42
N_SPLITS = 5
RANK_FRACTIONS = (0.05, 0.10, 0.20)
THRESHOLD = 0.5
PREFERRED_MODEL = "logistique_calibree"
NUMERIC = [
    "consumption_gap_pct",
    "idle_time_pct",
    "load_variability_pct",
]
CATEGORICAL = ["segment"]
FEATURES = NUMERIC + CATEGORICAL
OFFICIAL_FILES = ("energy_shifts_train.csv", "energy_shifts_evaluation.csv")


def make_preprocessor(numeric: list[str]) -> ColumnTransformer:
    numeric_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            (
                "encoder",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
            ),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, numeric),
            ("cat", categorical_pipe, CATEGORICAL),
        ],
        sparse_threshold=0.0,
    )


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
        PREFERRED_MODEL: make_calibrated_logistic(columns),
        "hist_gradient_boosting": make_boosting(columns),
    }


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
    """Precision, recall, and lift at ``cutoff_k``. Same population as NDCG."""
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


def evaluate_scores(y_true: np.ndarray, y_score: np.ndarray) -> dict[str, float]:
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
    order = [name for name in ("dummy", PREFERRED_MODEL, "hist_gradient_boosting") if name in summary.index]
    return summary.reindex(order)


def notebook_order(frame: pd.DataFrame) -> pd.DataFrame:
    """Same row order as ``load_shifts`` in the notebook."""
    ordered = frame.copy()
    ordered["observation_date"] = pd.to_datetime(ordered["observation_date"])
    return ordered.sort_values(["observation_date", "sample_id"]).reset_index(drop=True)


def binary_target(frame: pd.DataFrame) -> np.ndarray:
    labels = frame["target"].astype(str).str.strip().str.lower()
    return (labels == "yes").astype(int).to_numpy()


def fit_calibrated_logistic(train: pd.DataFrame, numeric: list[str] | None = None) -> CalibratedClassifierCV:
    """Fit on a training frame only. Row order matches the notebook."""
    columns = list(NUMERIC if numeric is None else numeric)
    ordered = notebook_order(train)
    model = make_calibrated_logistic(columns)
    model.fit(ordered[columns + CATEGORICAL], binary_target(ordered))
    return model


def require_columns(frame: pd.DataFrame, columns: list[str], file_label: str) -> None:
    missing = [column for column in columns if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing column(s): {', '.join(missing)} in {file_label}.")


def require_numeric_features(
    frame: pd.DataFrame,
    file_label: str,
    columns: list[str] | None = None,
) -> None:
    """Reject a non-numeric cell. Do not coerce it to NaN."""
    checked = list(NUMERIC if columns is None else columns)
    require_columns(frame, checked, file_label)
    for column in checked:
        raw = frame[column]
        numeric = pd.to_numeric(raw, errors="coerce")
        bad = numeric.isna()
        if not bool(bad.any()):
            continue
        idx = bad[bad].index[0]
        sample = frame.at[idx, "sample_id"] if "sample_id" in frame.columns else idx
        value = raw.at[idx]
        raise ValueError(
            f"Non-numeric value in {file_label}: sample_id={sample} column={column} value={value!r}."
        )


def predict_scores(model, frame: pd.DataFrame, numeric: list[str] | None = None) -> np.ndarray:
    """Probability of yes. Missing columns raise. NaN and unknown segments do not."""
    columns = list(NUMERIC if numeric is None else numeric)
    require_columns(frame, columns + CATEGORICAL, "model frame")
    scores = np.asarray(model.predict_proba(frame[columns + CATEGORICAL])[:, 1], dtype=float)
    return scores


def predict_labels(scores: np.ndarray, threshold: float = THRESHOLD) -> np.ndarray:
    return np.where(np.asarray(scores) >= threshold, "yes", "no")


def rank_scores(sample_ids: pd.Series, scores: np.ndarray) -> pd.DataFrame:
    """Rank 1 is the highest score. Ties break on sample_id ascending."""
    ranked = pd.DataFrame({"sample_id": sample_ids.to_numpy(), "score": np.asarray(scores, dtype=float)})
    ranked = ranked.sort_values(["score", "sample_id"], ascending=[False, True])
    ranked["rank"] = np.arange(1, len(ranked) + 1)
    ranked["prediction"] = predict_labels(ranked["score"].to_numpy())
    return ranked.sort_values("rank").reset_index(drop=True)


def project_root() -> Path:
    here = Path(__file__).resolve()
    for candidate in (here.parent, *here.parents):
        if (candidate / "submission.csv").is_file() and (candidate / "data").is_dir():
            return candidate
    raise FileNotFoundError("submission.csv was not found from src.model.")


def missing_official_files(data_dir: Path) -> list[str]:
    folder = Path(data_dir)
    return [name for name in OFFICIAL_FILES if not (folder / name).is_file()]


def missing_official_message(data_dir: Path) -> str | None:
    missing = missing_official_files(data_dir)
    if not missing:
        return None
    return (
        f"Fichiers manquants dans data/ : {missing}. "
        "Exportez le CSV complet depuis Mission Control > Data Explorer. "
        "Aucune donnée n'est générée automatiquement."
    )


def load_shift_tables(data_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read the official CSVs. Refuse a target on evaluation and a bad feature cell."""
    message = missing_official_message(data_dir)
    if message:
        raise FileNotFoundError(message)
    folder = Path(data_dir)
    train_name = "data/energy_shifts_train.csv"
    eval_name = "data/energy_shifts_evaluation.csv"
    train = pd.read_csv(folder / "energy_shifts_train.csv")
    evaluation = pd.read_csv(folder / "energy_shifts_evaluation.csv")
    if "target" in evaluation.columns:
        raise ValueError(f"L'évaluation contient un target : fichier inattendu ({eval_name}).")
    require_numeric_features(train, train_name)
    require_columns(train, CATEGORICAL + ["target", "sample_id"], train_name)
    require_numeric_features(evaluation, eval_name)
    require_columns(evaluation, CATEGORICAL + ["sample_id"], eval_name)
    return train, evaluation

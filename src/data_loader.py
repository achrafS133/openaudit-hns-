"""Schema validation and official CSV loading."""

from __future__ import annotations

import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import EVAL_FILE, OFFICIAL_FILES, TRAIN_FILE, eval_csv_path, train_csv_path
from src.features import CATEGORICAL, NUMERIC

_LEGACY_WARNED = False


@dataclass
class DegradedLoadResult:
    """Optional warnings when rows use imputation or unknown segments at score time."""

    frame: pd.DataFrame
    warnings: list[str] = field(default_factory=list)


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


def degraded_warnings(frame: pd.DataFrame) -> list[str]:
    """List rows that will rely on imputation or unknown segment encoding at predict time."""
    from src.config import KNOWN_SEGMENTS

    messages: list[str] = []
    for column in NUMERIC:
        if column not in frame.columns:
            continue
        na_mask = frame[column].isna()
        if bool(na_mask.any()):
            count = int(na_mask.sum())
            messages.append(
                f"Degraded: {count} row(s) with missing {column}; median imputation at score time."
            )
    if "segment" in frame.columns:
        unknown = ~frame["segment"].astype(str).isin(KNOWN_SEGMENTS)
        if bool(unknown.any()):
            count = int(unknown.sum())
            messages.append(
                f"Degraded: {count} row(s) with unseen segment; OneHotEncoder ignores unknown."
            )
    return messages


def wrap_degraded(frame: pd.DataFrame) -> DegradedLoadResult:
    return DegradedLoadResult(frame=frame, warnings=degraded_warnings(frame))


def _warn_legacy_path(path: Path) -> None:
    global _LEGACY_WARNED
    if _LEGACY_WARNED:
        return
    if path.parent.name != "raw":
        message = (
            f"Deprecation: loading {path.name} from {path.parent} — "
            f"prefer data/raw/{path.name}."
        )
        print(message, file=sys.stderr)
        warnings.warn(message, DeprecationWarning, stacklevel=3)
        _LEGACY_WARNED = True


def _root_from_data_dir(data_dir: Path | None) -> Path | None:
    if data_dir is None:
        return None
    folder = Path(data_dir)
    if folder.name == "data":
        return folder.parent
    if (folder / "data").is_dir():
        return folder
    return folder.parent if folder.parent.name != "data" else folder.parent.parent


def missing_official_files(data_dir: Path | None = None) -> list[str]:
    root = _root_from_data_dir(data_dir)
    missing: list[str] = []
    for name in OFFICIAL_FILES:
        path = train_csv_path(root) if name == TRAIN_FILE else eval_csv_path(root)
        if not path.is_file():
            missing.append(name)
    return missing


def missing_official_message(data_dir: Path | None = None) -> str | None:
    missing = missing_official_files(data_dir)
    if not missing:
        return None
    return (
        f"Fichiers manquants dans data/ : {missing}. "
        "Exportez le CSV complet depuis Mission Control > Data Explorer. "
        "Aucune donnée n'est générée automatiquement."
    )


def load_shift_tables(data_dir: Path | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read official CSVs from data/raw/ (or legacy data/*.csv). Refuse target on evaluation."""
    message = missing_official_message(data_dir)
    if message:
        raise FileNotFoundError(message)

    root = _root_from_data_dir(data_dir)
    train_path = train_csv_path(root)
    eval_path = eval_csv_path(root)
    if train_path.parent.name != "raw":
        _warn_legacy_path(train_path)
    if eval_path.parent.name != "raw":
        _warn_legacy_path(eval_path)

    train_name = str(train_path.relative_to(train_path.parents[1]))
    eval_name = str(eval_path.relative_to(eval_path.parents[1]))

    train = pd.read_csv(train_path)
    evaluation = pd.read_csv(eval_path)
    if "target" in evaluation.columns:
        raise ValueError(f"L'évaluation contient un target : fichier inattendu ({eval_name}).")
    require_numeric_features(train, train_name)
    require_columns(train, CATEGORICAL + ["target", "sample_id"], train_name)
    require_numeric_features(evaluation, eval_name)
    require_columns(evaluation, CATEGORICAL + ["sample_id"], eval_name)
    return train, evaluation


def notebook_order(frame: pd.DataFrame) -> pd.DataFrame:
    """Same row order as the notebook ``load_shifts``."""
    ordered = frame.copy()
    ordered["observation_date"] = pd.to_datetime(ordered["observation_date"])
    return ordered.sort_values(["observation_date", "sample_id"]).reset_index(drop=True)


def binary_target(frame: pd.DataFrame) -> np.ndarray:
    labels = frame["target"].astype(str).str.strip().str.lower()
    return (labels == "yes").astype(int).to_numpy()
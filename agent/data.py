"""Load the submission scores and the synthetic evaluation rows."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import eval_csv_path
from src.model import NUMERIC, require_columns, require_numeric_features
SEGMENTS = ("ligne_A", "ligne_B", "ligne_C")
OFFICIAL_ROWS = 600

_FRAME: pd.DataFrame | None = None


def project_root() -> Path:
    """Directory that contains submission.csv and data/."""
    here = Path(__file__).resolve()
    for candidate in (here.parent, *here.parents):
        if (candidate / "submission.csv").is_file() and (candidate / "data").is_dir():
            return candidate
    raise FileNotFoundError("submission.csv was not found from the agent package.")


def prepare_frame(frame: pd.DataFrame, *, official: bool = False, source: str = "audit frame") -> pd.DataFrame:
    """Check ids, scores, and columns. Do not invent missing values."""
    required = [
        "sample_id",
        "observation_date",
        "segment",
        *NUMERIC,
        "score",
        "rank",
        "prediction",
    ]
    require_columns(frame, required, source)
    require_numeric_features(frame, source, columns=[*NUMERIC, "score", "rank"])
    out = frame.copy()
    out["sample_id"] = out["sample_id"].astype(str)
    out["observation_date"] = pd.to_datetime(out["observation_date"]).dt.strftime("%Y-%m-%d")
    out["segment"] = out["segment"].astype(str)
    out["prediction"] = out["prediction"].astype(str)
    for column in (*NUMERIC, "score", "rank"):
        out[column] = pd.to_numeric(out[column], errors="raise")
    if out["sample_id"].duplicated().any():
        raise ValueError("sample_id values are not unique.")
    if not out["score"].between(0, 1).all():
        raise ValueError("Scores must be inside [0, 1].")
    if official and len(out) != OFFICIAL_ROWS:
        raise ValueError(f"Expected {OFFICIAL_ROWS} evaluation rows, found {len(out)}.")
    out["rank"] = out["rank"].astype(int)
    return out.reset_index(drop=True)


def load_audit_frame(root: Path | None = None) -> pd.DataFrame:
    """Merge submission.csv with the evaluation file. There is no target to read."""
    root = root or project_root()
    eval_path = eval_csv_path(root)
    eval_name = str(eval_path.relative_to(root)) if eval_path.is_relative_to(root) else eval_path.name
    submission = pd.read_csv(root / "submission.csv")
    evaluation = pd.read_csv(eval_path)
    if "target" in evaluation.columns:
        raise ValueError(f"The evaluation file must not contain a target column ({eval_name}).")
    require_columns(evaluation, ["sample_id", "observation_date", "segment", *NUMERIC], eval_name)
    require_numeric_features(evaluation, eval_name)
    merged = evaluation.merge(submission, on="sample_id", how="inner", validate="one_to_one")
    return prepare_frame(merged, official=True, source=eval_name)


def get_frame() -> pd.DataFrame:
    """Cached official frame."""
    global _FRAME
    if _FRAME is None:
        _FRAME = load_audit_frame()
    return _FRAME


def top_sample_id(frame: pd.DataFrame | None = None) -> str:
    """sample_id with the best (lowest) global rank."""
    data = get_frame() if frame is None else frame
    return str(data.sort_values(["rank", "sample_id"]).iloc[0]["sample_id"])

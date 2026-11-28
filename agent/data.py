"""Load the submission scores and the synthetic evaluation rows."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

NUMERIC = [
    "consumption_gap_pct",
    "idle_time_pct",
    "load_variability_pct",
]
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


def prepare_frame(frame: pd.DataFrame, *, official: bool = False) -> pd.DataFrame:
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
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    out = frame.copy()
    out["sample_id"] = out["sample_id"].astype(str)
    out["observation_date"] = pd.to_datetime(out["observation_date"]).dt.strftime("%Y-%m-%d")
    out["segment"] = out["segment"].astype(str)
    out["prediction"] = out["prediction"].astype(str)
    for column in (*NUMERIC, "score"):
        out[column] = pd.to_numeric(out[column], errors="coerce")
    out["rank"] = pd.to_numeric(out["rank"], errors="coerce")
    if out[required].isna().any().any():
        raise ValueError("Audit frame contains missing values after conversion.")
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
    submission = pd.read_csv(root / "submission.csv")
    evaluation = pd.read_csv(root / "data" / "energy_shifts_evaluation.csv")
    if "target" in evaluation.columns:
        raise ValueError("The evaluation file must not contain a target column.")
    merged = evaluation.merge(submission, on="sample_id", how="inner", validate="one_to_one")
    return prepare_frame(merged, official=True)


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

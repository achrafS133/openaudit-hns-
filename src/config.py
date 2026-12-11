"""Single source for paths and training constants."""

from __future__ import annotations

from pathlib import Path

RANDOM_STATE = 42
N_SPLITS = 5
RANK_FRACTIONS = (0.05, 0.10, 0.20)
TOP_K_AUDIT = 15
THRESHOLD = 0.5
PREFERRED_MODEL = "logistique_calibree"

TRAIN_FILE = "energy_shifts_train.csv"
EVAL_FILE = "energy_shifts_evaluation.csv"
OFFICIAL_FILES = (TRAIN_FILE, EVAL_FILE)

OFFICIAL_TRAIN_ROWS = 1800
OFFICIAL_EVAL_ROWS = 600

SUBMISSION_SHA256 = (
    "656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842"
)

KNOWN_SEGMENTS = frozenset({"ligne_A", "ligne_B", "ligne_C"})


def project_root() -> Path:
    here = Path(__file__).resolve()
    for candidate in (here.parent, *here.parents):
        if (candidate / "submission.csv").is_file() and (candidate / "data").is_dir():
            return candidate
    raise FileNotFoundError("submission.csv was not found from src.config.")


def repo_paths(root: Path | None = None) -> dict[str, Path]:
    root = root or project_root()
    data_dir = root / "data"
    raw_dir = data_dir / "raw"
    return {
        "root": root,
        "data_dir": data_dir,
        "raw_dir": raw_dir,
        "processed_dir": data_dir / "processed",
        "reports_dir": root / "reports",
        "submission": root / "submission.csv",
        "cv_metrics": root / "reports" / "cv_metrics.csv",
    }


ROOT = project_root()
DATA_DIR = ROOT / "data"
DATA_RAW_DIR = DATA_DIR / "raw"
DATA_PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = ROOT / "reports"
SUBMISSION_PATH = ROOT / "submission.csv"
CV_METRICS_PATH = REPORTS_DIR / "cv_metrics.csv"


def train_csv_path(root: Path | None = None) -> Path:
    paths = repo_paths(root)
    raw = paths["raw_dir"] / TRAIN_FILE
    if raw.is_file():
        return raw
    legacy = paths["data_dir"] / TRAIN_FILE
    if legacy.is_file():
        return legacy
    return raw


def eval_csv_path(root: Path | None = None) -> Path:
    paths = repo_paths(root)
    raw = paths["raw_dir"] / EVAL_FILE
    if raw.is_file():
        return raw
    legacy = paths["data_dir"] / EVAL_FILE
    if legacy.is_file():
        return legacy
    return raw
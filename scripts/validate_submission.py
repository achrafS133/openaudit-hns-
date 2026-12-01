"""Check submission.csv against the official evaluation ids. Exit non-zero on failure.

Does not modify submission.csv.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.config import eval_csv_path
from src.model import project_root

EXPECTED_ROWS = 600
COLUMNS = ["sample_id", "score", "rank", "prediction"]


def validate(submission: pd.DataFrame, evaluation_ids: pd.Series, *, expected_rows: int = EXPECTED_ROWS) -> list[str]:
    errors: list[str] = []
    missing = [column for column in COLUMNS if column not in submission.columns]
    if missing:
        return [f"Missing column(s): {', '.join(missing)} in submission.csv."]
    frame = submission[COLUMNS].copy()
    if len(frame) != expected_rows:
        errors.append(f"Expected {expected_rows} rows, found {len(frame)}.")
    if frame["sample_id"].duplicated().any():
        errors.append("sample_id values are not unique.")
    if frame[COLUMNS].isna().any().any():
        errors.append("submission.csv contains NaN.")
    scores = pd.to_numeric(frame["score"], errors="coerce")
    scores_ok = scores.notna().all() and np.isfinite(scores.to_numpy(dtype=float)).all()
    if not scores_ok:
        errors.append("score must be a finite number.")
    else:
        if not scores.between(0, 1).all():
            errors.append("score must be inside [0, 1].")
        expected_label = np.where(scores.to_numpy() >= 0.5, "yes", "no")
        if not np.array_equal(frame["prediction"].astype(str).to_numpy(), expected_label):
            errors.append("prediction must be yes if and only if score >= 0.5.")
        ranked = frame.assign(score=scores).sort_values(["score", "sample_id"], ascending=[False, True])
        actual_rank = pd.to_numeric(ranked["rank"], errors="coerce").to_numpy()
        expected_rank = np.arange(1, len(frame) + 1)
        if actual_rank.shape != expected_rank.shape or not np.array_equal(actual_rank, expected_rank):
            errors.append(
                "rank is not 1..N in descending score order with sample_id ascending as the tie break."
            )
    submitted_ids = set(frame["sample_id"].astype(str))
    evaluation_set = set(evaluation_ids.astype(str))
    if submitted_ids != evaluation_set:
        errors.append("sample_id values are not exactly the evaluation ids.")
    return errors


def validate_paths(submission_path: Path, evaluation_path: Path) -> list[str]:
    if not submission_path.is_file():
        return [f"Missing file {submission_path.name}."]
    if not evaluation_path.is_file():
        return [f"Missing file {evaluation_path.name}."]
    submission = pd.read_csv(submission_path)
    evaluation = pd.read_csv(evaluation_path)
    if "sample_id" not in evaluation.columns:
        return ["Missing column sample_id in the evaluation file."]
    return validate(submission, evaluation["sample_id"])


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    root = project_root()
    submission_path = Path(args[0]) if args else root / "submission.csv"
    evaluation_path = Path(args[1]) if len(args) > 1 else eval_csv_path()
    errors = validate_paths(submission_path, evaluation_path)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"{submission_path.name}: {EXPECTED_ROWS} rows, ranks and predictions match the score rule.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

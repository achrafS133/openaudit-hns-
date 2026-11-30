"""Write Top-K audit queue from frozen submission.csv (does not refit or rewrite submission)."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from agent.explain import load_params
from src.audit_queue import export_audit_queue
from src.config import REPORTS_DIR, TOP_K_AUDIT, eval_csv_path, project_root


def main() -> int:
    root = project_root()
    submission = pd.read_csv(root / "submission.csv")
    evaluation = pd.read_csv(eval_csv_path(root))
    params = load_params()
    csv_path, json_path = export_audit_queue(
        submission,
        evaluation,
        params,
        REPORTS_DIR,
        limit=TOP_K_AUDIT,
    )
    print(f"Wrote {csv_path.relative_to(root)} and {json_path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
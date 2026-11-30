"""Prioritized audit queue from submission ranks (no automatic line shutdown)."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.config import TOP_K_AUDIT
from src.shift_explain import explain_ranked_head


def build_audit_queue(
    submission: pd.DataFrame,
    evaluation: pd.DataFrame,
    params: dict,
    *,
    limit: int = TOP_K_AUDIT,
) -> list[dict]:
    """Top ``limit`` ranks with score, prediction, and contribution drivers."""
    return explain_ranked_head(submission, evaluation, params, limit=limit)


def line_share_summary(submission: pd.DataFrame, evaluation: pd.DataFrame, limit: int = TOP_K_AUDIT) -> dict:
    """Segment counts on the audit queue head (informational)."""
    merged = evaluation.merge(
        submission[["sample_id", "rank"]],
        on="sample_id",
        how="inner",
    )
    head = merged.sort_values(["rank", "sample_id"]).head(limit)
    counts = head["segment"].value_counts().to_dict()
    return {str(k): int(v) for k, v in counts.items()}


def export_audit_queue(
    submission: pd.DataFrame,
    evaluation: pd.DataFrame,
    params: dict,
    reports_dir: Path,
    *,
    limit: int = TOP_K_AUDIT,
) -> tuple[Path, Path]:
    """Write CSV and JSON under reports/."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    rows = build_audit_queue(submission, evaluation, params, limit=limit)
    flat = []
    for row in rows:
        drivers = row.get("contributions", [])
        flat.append(
            {
                "sample_id": row["sample_id"],
                "rank": row["rank"],
                "score": row["score"],
                "prediction": row.get("prediction"),
                "drivers_json": json.dumps(drivers, ensure_ascii=False),
            }
        )
    frame = pd.DataFrame(flat)
    csv_path = reports_dir / f"audit_queue_top{limit}.csv"
    json_path = reports_dir / f"audit_queue_top{limit}.json"
    frame.to_csv(csv_path, index=False)
    payload = {
        "limit": limit,
        "line_share": line_share_summary(submission, evaluation, limit=limit),
        "rows": rows,
    }
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return csv_path, json_path
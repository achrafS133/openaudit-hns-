"""Aggregate CV metrics and audit queue into reports/dossier.md (no ROI figures)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.config import CV_METRICS_PATH, REPORTS_DIR, SUBMISSION_SHA256, TOP_K_AUDIT, project_root


FORBIDDEN_TERMS = ("shutdown", "MAD", "DH", "ROI", "dirham")


def main() -> int:
    root = project_root()
    lines: list[str] = [
        "# OpenAudit-HNS — evaluation dossier",
        "",
        "Synthetic data; simulated target. A person decides; the score does not stop a line.",
        "",
        f"**submission.csv** sha256: `{SUBMISSION_SHA256}`",
        "",
        "## Metrics source",
        "",
        f"- `reports/{CV_METRICS_PATH.name}` — day-blocked CV (train only)",
        "- `reports/cv_metrics_flat.csv` — flat summary",
        "- `reports/oof_predictions.csv` — pooled OOF scores (train only)",
        "",
        "The 600-row evaluation file has **no target** and is not used for labeled metrics.",
        "",
    ]
    flat_path = REPORTS_DIR / "cv_metrics_flat.csv"
    if flat_path.is_file():
        flat = pd.read_csv(flat_path)
        preferred = flat.loc[flat["model"] == "logistique_calibree"]
        top = preferred.loc[preferred["metric"].isin(["pr_auc", "precision@10", "recall@10", "lift@10"])]
        lines.append("### Retained model (CV means)")
        lines.append("")
        lines.append("| metric | mean | std |")
        lines.append("| --- | --- | --- |")
        for row in top.itertuples(index=False):
            lines.append(f"| {row.metric} | {row.mean} | {row.std} |")
        lines.append("")
    queue_json = REPORTS_DIR / f"audit_queue_top{TOP_K_AUDIT}.json"
    if queue_json.is_file():
        payload = json.loads(queue_json.read_text(encoding="utf-8"))
        lines.append(f"## Top-{TOP_K_AUDIT} audit queue")
        lines.append("")
        lines.append(f"Line share (informational): `{payload.get('line_share', {})}`")
        lines.append("")
        for row in payload.get("rows", [])[:5]:
            lines.append(
                f"- rank {row['rank']}: `{row['sample_id']}` score={row['score']}"
            )
        lines.append("")
    body = "\n".join(lines)
    lowered = body.lower()
    for term in FORBIDDEN_TERMS:
        if term.lower() in lowered:
            raise ValueError(f"Dossier must not contain forbidden term: {term}")
    out = REPORTS_DIR / "dossier.md"
    out.write_text(body, encoding="utf-8")
    print(f"Wrote {out.relative_to(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
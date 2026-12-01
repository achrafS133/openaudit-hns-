"""Audit queue guardrails: Top-15 order, drivers, no shutdown/ROI copy."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from agent.explain import load_params
from src.audit_queue import build_audit_queue, export_audit_queue
from src.config import TOP_K_AUDIT

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = ("shutdown", "DH", "MAD", "ROI", "dirham")


def test_audit_queue_top15_order() -> None:
    submission = pd.read_csv(ROOT / "submission.csv")
    evaluation = pd.read_csv(ROOT / "data" / "raw" / "energy_shifts_evaluation.csv")
    params = load_params()
    rows = build_audit_queue(submission, evaluation, params, limit=TOP_K_AUDIT)
    assert len(rows) == TOP_K_AUDIT
    ranks = [row["rank"] for row in rows]
    assert ranks == list(range(1, TOP_K_AUDIT + 1))
    for row in rows:
        assert "contributions" in row and row["contributions"]


def test_export_audit_queue_no_forbidden_terms(tmp_path: Path) -> None:
    submission = pd.read_csv(ROOT / "submission.csv")
    evaluation = pd.read_csv(ROOT / "data" / "raw" / "energy_shifts_evaluation.csv")
    params = load_params()
    _, json_path = export_audit_queue(submission, evaluation, params, tmp_path, limit=TOP_K_AUDIT)
    text = json_path.read_text(encoding="utf-8").lower()
    for term in FORBIDDEN:
        assert term.lower() not in text
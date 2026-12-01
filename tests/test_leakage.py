"""Evaluation file must not enter train metrics or OOF labels."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_evaluation_csv_has_no_target() -> None:
    evaluation = pd.read_csv(ROOT / "data" / "raw" / "energy_shifts_evaluation.csv")
    assert "target" not in evaluation.columns
    assert len(evaluation) == 600


def test_export_cv_does_not_touch_evaluation_ids() -> None:
    oof = pd.read_csv(ROOT / "reports" / "oof_predictions.csv")
    train_ids = set(pd.read_csv(ROOT / "data" / "raw" / "energy_shifts_train.csv")["sample_id"].astype(str))
    eval_ids = set(pd.read_csv(ROOT / "data" / "raw" / "energy_shifts_evaluation.csv")["sample_id"].astype(str))
    oof_ids = set(oof["sample_id"].astype(str))
    assert oof_ids.isdisjoint(eval_ids)
    assert oof_ids.issubset(train_ids)


def test_load_shift_tables_rejects_eval_target(tmp_path: Path) -> None:
    from src.data_loader import load_shift_tables

    data = tmp_path / "data" / "raw"
    data.mkdir(parents=True)
    (data / "energy_shifts_train.csv").write_text(
        "sample_id,observation_date,segment,consumption_gap_pct,idle_time_pct,load_variability_pct,target,split\n"
        "t1,2026-09-01,ligne_A,1,1,1,yes,train\n",
        encoding="utf-8",
    )
    (data / "energy_shifts_evaluation.csv").write_text(
        "sample_id,observation_date,segment,consumption_gap_pct,idle_time_pct,load_variability_pct,target,split\n"
        "e1,2026-10-31,ligne_A,1,1,1,yes,evaluation\n",
        encoding="utf-8",
    )
    (tmp_path / "submission.csv").write_text("sample_id,score,rank,prediction\ne1,0.1,1,no\n", encoding="utf-8")
    with pytest.raises(ValueError, match="target"):
        load_shift_tables(tmp_path / "data")
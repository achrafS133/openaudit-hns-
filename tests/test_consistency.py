"""Stage 1 checks: submission equivalence, load errors, and the validator."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from agent.data import load_audit_frame
from agent.explain import export_logistic_params
from src.model import fit_calibrated_logistic, predict_scores

ROOT = Path(__file__).resolve().parents[1]
TRAIN = ROOT / "data" / "raw" / "energy_shifts_train.csv"
EVALUATION = ROOT / "data" / "raw" / "energy_shifts_evaluation.csv"
SUBMISSION = ROOT / "submission.csv"


@pytest.fixture(scope="module")
def official_model():
    train = pd.read_csv(TRAIN)
    return fit_calibrated_logistic(train)


def test_refit_matches_submission(official_model) -> None:
    evaluation = pd.read_csv(EVALUATION)
    submission = pd.read_csv(SUBMISSION)
    scores = predict_scores(official_model, evaluation)
    got = pd.DataFrame({"sample_id": evaluation["sample_id"].to_numpy(), "score": scores})
    merged = submission.merge(got, on="sample_id", suffixes=("_file", "_model"))
    assert len(merged) == len(submission) == 600
    if not np.allclose(merged["score_file"], merged["score_model"], rtol=1e-5, atol=1e-6):
        diff = (merged["score_file"] - merged["score_model"]).abs()
        worst = merged.assign(diff=diff).sort_values("diff", ascending=False).head(5)
        file_order = submission.sort_values(["score", "sample_id"], ascending=[False, True])["sample_id"].tolist()
        model_order = (
            got.sort_values(["score", "sample_id"], ascending=[False, True])["sample_id"].tolist()
        )
        raise AssertionError(
            f"max abs diff {float(diff.max())}; rank order differs {file_order != model_order}; "
            f"worst sample_ids {worst['sample_id'].tolist()}"
        )
    file_order = submission.sort_values("rank")["sample_id"].tolist()
    model_order = got.sort_values(["score", "sample_id"], ascending=[False, True])["sample_id"].tolist()
    assert file_order == model_order


def test_model_accepts_nan_and_unknown_segment(official_model, tmp_path: Path) -> None:
    probe = tmp_path / "probe.csv"
    probe.write_text(
        "sample_id,segment,consumption_gap_pct,idle_time_pct,load_variability_pct\n"
        "p-nan,ligne_A,,1,1\n"
        "p-unknown,ligne_inconnue,1,1,1\n",
        encoding="utf-8",
    )
    frame = pd.read_csv(probe)
    scores = predict_scores(official_model, frame)
    assert scores.shape == (2,)
    assert np.isfinite(scores).all()
    assert np.all((scores >= 0.0) & (scores <= 1.0))


def test_missing_column_raises(official_model, tmp_path: Path) -> None:
    path = tmp_path / "missing.csv"
    path.write_text(
        "sample_id,segment,idle_time_pct,load_variability_pct\n"
        "s1,ligne_A,1,1\n",
        encoding="utf-8",
    )
    frame = pd.read_csv(path)
    with pytest.raises(ValueError, match="consumption_gap_pct"):
        predict_scores(official_model, frame)


def test_all_zeros_score_is_finite(official_model, tmp_path: Path) -> None:
    path = tmp_path / "zeros.csv"
    path.write_text(
        "sample_id,segment,consumption_gap_pct,idle_time_pct,load_variability_pct\n"
        "z1,ligne_A,0,0,0\n",
        encoding="utf-8",
    )
    scores = predict_scores(official_model, pd.read_csv(path))
    assert scores.shape == (1,)
    assert np.isfinite(scores).all()
    assert np.all((scores >= 0.0) & (scores <= 1.0))


def test_loader_names_non_numeric_cell(tmp_path: Path) -> None:
    data_dir = tmp_path / "data" / "raw"
    data_dir.mkdir(parents=True)
    (data_dir / "energy_shifts_evaluation.csv").write_text(
        "sample_id,observation_date,segment,consumption_gap_pct,idle_time_pct,load_variability_pct,split\n"
        "energy-loss-probe,2026-11-01,ligne_A,ok ,1,1,evaluation\n",
        encoding="utf-8",
    )
    (tmp_path / "submission.csv").write_text(
        "sample_id,score,rank,prediction\nenergy-loss-probe,0.2,1,no\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError) as caught:
        load_audit_frame(tmp_path)
    message = str(caught.value)
    assert "energy-loss-probe" in message
    assert "consumption_gap_pct" in message
    assert "ok " in message
    assert "energy_shifts_evaluation.csv" in message


def test_loader_names_missing_column(tmp_path: Path) -> None:
    data_dir = tmp_path / "data" / "raw"
    data_dir.mkdir(parents=True)
    (data_dir / "energy_shifts_evaluation.csv").write_text(
        "sample_id,observation_date,segment,idle_time_pct,load_variability_pct,split\n"
        "s1,2026-11-01,ligne_A,1,1,evaluation\n",
        encoding="utf-8",
    )
    (tmp_path / "submission.csv").write_text(
        "sample_id,score,rank,prediction\ns1,0.2,1,no\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="consumption_gap_pct"):
        load_audit_frame(tmp_path)


def test_validate_submission_accepts_official_file() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_submission.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_validate_submission_rejects_tiny_frame(tmp_path: Path) -> None:
    submission = tmp_path / "submission.csv"
    evaluation = tmp_path / "evaluation.csv"
    submission.write_text(
        "sample_id,score,rank,prediction\ns1,1.5,1,yes\n",
        encoding="utf-8",
    )
    evaluation.write_text("sample_id\ns1\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_submission.py"), str(submission), str(evaluation)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert result.stderr.strip()


def test_flat_cv_matches_notebook_csv() -> None:
    """dummy and logistique_calibree match cv_metrics.csv at 4 decimals.

    hist_gradient_boosting does not. That gap is recorded in docs and
    cv_metrics.csv is left unchanged. ndcg rows are new and are not in
    cv_metrics.csv, so they are not compared here.
    """
    flat = pd.read_csv(ROOT / "reports" / "cv_metrics_flat.csv")
    assert list(flat.columns) == ["model", "metric", "mean", "std"]
    assert set(flat["model"]) >= {"dummy", "rule_baseline", "logistique_calibree", "hist_gradient_boosting"}
    stored = pd.read_csv(ROOT / "reports" / "cv_metrics.csv", header=[0, 1], index_col=0)
    for row in flat.itertuples(index=False):
        if row.model in ("hist_gradient_boosting", "rule_baseline"):
            continue
        if row.metric not in stored.columns.get_level_values(0):
            continue
        for stat in ("mean", "std"):
            fresh = float(getattr(row, stat))
            saved = float(stored.loc[row.model, (row.metric, stat)])
            assert fresh == pytest.approx(saved, abs=5.1e-5)


def test_oof_file_is_train_only() -> None:
    oof = pd.read_csv(ROOT / "reports" / "oof_predictions.csv")
    assert list(oof.columns) == ["fold", "sample_id", "segment", "score", "y"]
    assert set(oof["y"]).issubset({0, 1})
    train_ids = set(pd.read_csv(TRAIN)["sample_id"].astype(str))
    eval_ids = set(pd.read_csv(EVALUATION)["sample_id"].astype(str))
    assert set(oof["sample_id"].astype(str)).issubset(train_ids)
    assert set(oof["sample_id"].astype(str)).isdisjoint(eval_ids)


def test_exported_coefficients_match_frozen_file(tmp_path: Path) -> None:
    payload = export_logistic_params(dest=tmp_path / "logistic_params.json")
    frozen = json.loads((ROOT / "agent" / "logistic_params.json").read_text(encoding="utf-8"))
    for key, value in frozen["coefficients"].items():
        assert payload["coefficients"][key] == pytest.approx(value, rel=0.0, abs=1e-8)
    for key, value in frozen["segment_coefficients"].items():
        assert payload["segment_coefficients"][key] == pytest.approx(value, rel=0.0, abs=1e-8)
    assert payload["intercept"] == pytest.approx(frozen["intercept"], rel=0.0, abs=1e-8)


def test_entrypoints_do_not_use_the_legacy_pipeline() -> None:
    app_source = (ROOT / "app.py").read_text(encoding="utf-8")
    cli_source = (ROOT / "scripts" / "run_cli.py").read_text(encoding="utf-8")
    assert "src.pipeline" not in app_source
    assert "src.pipeline" not in cli_source
    assert "data_gen" not in app_source
    assert 'evaluation["target"]' not in app_source
    assert 'evaluation["target"]' not in cli_source

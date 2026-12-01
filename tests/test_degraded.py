"""Degraded mode: NaN and unknown segments score with warnings."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.data_loader import degraded_warnings, wrap_degraded
from src.model import fit_calibrated_logistic, predict_scores

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def official_model():
    train = pd.read_csv(ROOT / "data" / "raw" / "energy_shifts_train.csv")
    return fit_calibrated_logistic(train)


def test_degraded_warnings_listed() -> None:
    frame = pd.DataFrame(
        {
            "sample_id": ["p1", "p2"],
            "segment": ["ligne_A", "ligne_unknown"],
            "consumption_gap_pct": [np.nan, 10.0],
            "idle_time_pct": [5.0, 5.0],
            "load_variability_pct": [1.0, 1.0],
        }
    )
    result = wrap_degraded(frame)
    assert result.warnings
    assert any("missing" in w.lower() for w in result.warnings)
    assert any("unseen segment" in w.lower() for w in result.warnings)


def test_predict_finite_under_degraded(official_model, tmp_path: Path) -> None:
    frame = pd.DataFrame(
        {
            "sample_id": ["p-nan", "p-unknown"],
            "segment": ["ligne_A", "ligne_inconnue"],
            "consumption_gap_pct": [np.nan, 1.0],
            "idle_time_pct": [1.0, 1.0],
            "load_variability_pct": [1.0, 1.0],
        }
    )
    warnings = degraded_warnings(frame)
    assert warnings
    scores = predict_scores(official_model, frame)
    assert np.isfinite(scores).all()
    assert np.all((scores >= 0) & (scores <= 1))
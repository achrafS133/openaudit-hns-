"""Checks for src.savings. No server, no network."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.savings import PlantInputs, best_fraction, savings_at, savings_curve

ROOT = Path(__file__).resolve().parents[1]
OOF = pd.read_csv(ROOT / "reports" / "oof_predictions.csv")


def test_hand_example() -> None:
    """Toy frame: 4 shifts, 2 drifting, the model ranks both on top."""
    oof = pd.DataFrame({"score": [0.9, 0.8, 0.2, 0.1], "y": [1, 1, 0, 0]})
    inputs = PlantInputs(
        annual_kwh=4000, price_mad_per_kwh=1.0, shifts_per_year=4,
        excess_pct=0.5, fix_rate=1.0, audit_cost_mad=100,
    )
    result = savings_at(oof, 0.5, inputs)
    # e = 1000 kWh, 2 drifting, audit 2, recall 1 -> recovered 2 * 1000 * 0.5 = 1000 kWh
    assert result["model_kwh_recovered"] == pytest.approx(1000)
    assert result["model_net_mad"] == pytest.approx(1000 - 2 * 100)
    # random recall = 0.5 -> 500 kWh recovered, same audit cost
    assert result["random_net_mad"] == pytest.approx(500 - 200)


def test_model_beats_random_on_oof() -> None:
    result = savings_at(OOF, 0.10)
    assert result["gain_vs_random_mad"] > 0


def test_curve_and_best_fraction() -> None:
    curve = savings_curve(OOF, steps=10)
    assert len(curve) == 10
    best = best_fraction(curve)
    assert 0 < best["fraction"] <= 1
    assert best["net_mad"] == pytest.approx(curve["model_net_mad"].max())


def test_full_audit_equals_random() -> None:
    result = savings_at(OOF, 1.0)
    assert result["model_net_mad"] == pytest.approx(result["random_net_mad"])


def test_invalid_inputs_raise() -> None:
    with pytest.raises(ValueError):
        savings_at(OOF, 0.1, PlantInputs(fix_rate=1.5))
    with pytest.raises(ValueError):
        savings_at(OOF, 0.1, PlantInputs(annual_kwh=0))

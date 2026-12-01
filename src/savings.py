"""Estimated savings in MAD for a given audit budget.

Author: SOUBAI Zakaria (process engineering view). Reuses "src.capacity".

The question: "If the crew audits the top "fraction" of shifts ranked by the
model, how much energy and money is recovered per year, net of the audit
cost?" Every plant value (annual energy, price, excess on a drifting shift,
correction rate, audit cost) is an INPUT chosen by the user. None comes from
the data files, and none is a measured plant value. Only the share of drifting
shifts (prevalence) and the recall at the cutoff come from the pooled
out-of-fold scores in "reports/oof_predictions.csv".

Arithmetic, per year:

- energy per shift            e = annual_kwh / shifts_per_year
- drifting shifts             D = shifts_per_year * prevalence
- shifts audited              A = shifts_per_year * fraction
- drifting shifts caught      C = D * recall(fraction)
- energy recovered (kWh)      R = C * e * excess_pct * fix_rate
- gross saving (MAD)          G = R * price
- audit cost (MAD)            K = A * audit_cost
- net saving (MAD)            N = G - K

The random-audit baseline uses recall = fraction (capped at 1).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

from src.capacity import capacity_at


@dataclass(frozen=True)
class PlantInputs:
    """User assumptions. Defaults are illustrative, not plant values."""

    annual_kwh: float = 5_000_000.0
    price_mad_per_kwh: float = 1.2
    shifts_per_year: int = 3 * 365 * 3  # 3 shifts a day, 365 days, 3 lines
    excess_pct: float = 0.15  # extra consumption of a drifting shift
    fix_rate: float = 0.70  # share of a confirmed drift that is corrected
    audit_cost_mad: float = 150.0  # cost of one field check

    def validate(self) -> None:
        if self.annual_kwh <= 0 or self.shifts_per_year <= 0:
            raise ValueError("annual_kwh and shifts_per_year must be positive.")
        if self.price_mad_per_kwh < 0 or self.audit_cost_mad < 0:
            raise ValueError("price and audit cost cannot be negative.")
        for name in ("excess_pct", "fix_rate"):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1.")


def _economics(inputs: PlantInputs, fraction: float, recall: float, prevalence: float) -> dict[str, float]:
    used = min(max(float(fraction), 0.0), 1.0)
    energy_per_shift = inputs.annual_kwh / inputs.shifts_per_year
    drifting = inputs.shifts_per_year * prevalence
    audited = inputs.shifts_per_year * used
    caught = drifting * recall
    recovered_kwh = caught * energy_per_shift * inputs.excess_pct * inputs.fix_rate
    gross = recovered_kwh * inputs.price_mad_per_kwh
    cost = audited * inputs.audit_cost_mad
    return {
        "fraction": used,
        "shifts_audited": audited,
        "drifting_caught": caught,
        "kwh_recovered": recovered_kwh,
        "gross_mad": gross,
        "audit_cost_mad": cost,
        "net_mad": gross - cost,
    }


def savings_at(oof: pd.DataFrame, fraction: float, inputs: PlantInputs | None = None) -> dict[str, float]:
    """Model-ranked and random-audit economics at one audit fraction."""
    plant = inputs or PlantInputs()
    plant.validate()
    cap = capacity_at(oof, fraction)
    prevalence = float(np.asarray(oof["y"], dtype=float).mean())
    model_recall = 0.0 if np.isnan(cap["recall"]) else float(cap["recall"])
    random_recall = float(cap["baseline_recall"])
    model = _economics(plant, fraction, model_recall, prevalence)
    random = _economics(plant, fraction, random_recall, prevalence)
    return {
        **{f"model_{k}": v for k, v in model.items()},
        "random_net_mad": random["net_mad"],
        "random_kwh_recovered": random["kwh_recovered"],
        "gain_vs_random_mad": model["net_mad"] - random["net_mad"],
        "prevalence": prevalence,
        "recall": model_recall,
        "precision": float(cap["precision"]),
    }


def savings_curve(oof: pd.DataFrame, inputs: PlantInputs | None = None, steps: int = 20) -> pd.DataFrame:
    """Net saving for audit fractions 5%, 10%, ... 100%."""
    fractions = np.linspace(1.0 / steps, 1.0, steps)
    rows = [savings_at(oof, f, inputs) for f in fractions]
    return pd.DataFrame(rows)


def best_fraction(curve: pd.DataFrame) -> dict[str, float]:
    """Audit fraction with the highest model net saving on the curve."""
    row = curve.loc[curve["model_net_mad"].idxmax()]
    return {"fraction": float(row["model_fraction"]), "net_mad": float(row["model_net_mad"])}


def describe_inputs(inputs: PlantInputs) -> dict[str, float]:
    return asdict(inputs)

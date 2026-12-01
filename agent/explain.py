"""Per-row drivers from the frozen logistic regression. The agent never refits."""

from __future__ import annotations

import json
from pathlib import Path

from agent.data import project_root
from src.config import train_csv_path
from src.model import NUMERIC, fit_calibrated_logistic

PARAMS_NAME = "logistic_params.json"


def params_path(root: Path | None = None) -> Path:
    return (root or project_root()) / "agent" / PARAMS_NAME


def load_params(path: Path | None = None) -> dict:
    """Read coefficients and scaler statistics. Raise if the file is missing."""
    file_path = path or params_path()
    if not file_path.is_file():
        raise FileNotFoundError(
            f"Missing {file_path.name}. Run python -m agent.explain once to export it from the training CSV."
        )
    return json.loads(file_path.read_text(encoding="utf-8"))


def contributions(row: dict, params: dict) -> list[dict]:
    """contribution = standardized value * coefficient, plus the segment effect."""
    drivers: list[dict] = []
    for index, feature in enumerate(params["numeric"]):
        raw = float(row[feature])
        scale = float(params["scale"][index]) or 1.0
        standardized = (raw - float(params["mean"][index])) / scale
        contribution = standardized * float(params["coefficients"][feature])
        drivers.append(
            {
                "feature": feature,
                "raw_pct": raw,
                "contribution": contribution,
                "direction": "raises" if contribution >= 0 else "lowers",
            }
        )
    segment = str(row["segment"])
    segment_effect = float(params["segment_coefficients"].get(segment, 0.0))
    drivers.append(
        {
            "feature": "segment",
            "segment": segment,
            "raw_pct": None,
            "contribution": segment_effect,
            "direction": "raises" if segment_effect >= 0 else "lowers",
        }
    )
    drivers.sort(key=lambda item: abs(item["contribution"]), reverse=True)
    return drivers


def export_logistic_params(train_csv: Path | None = None, dest: Path | None = None) -> dict:
    """Fit src.model on the training CSV only and export the logistic coefficients."""
    import pandas as pd

    root = project_root()
    train_csv = train_csv or train_csv_path(root)
    dest = dest or params_path(root)
    train = pd.read_csv(train_csv)
    if "target" not in train.columns:
        raise ValueError("Training CSV must contain target. Do not point this at the evaluation file.")
    model = fit_calibrated_logistic(train)
    pipeline = model.calibrated_classifiers_[0].estimator
    scaler = pipeline.named_steps["prep"].named_transformers_["num"].named_steps["scaler"]
    names = list(pipeline.named_steps["prep"].get_feature_names_out())
    values = [float(value) for value in pipeline.named_steps["clf"].coef_.ravel()]
    coefficients: dict[str, float] = {}
    segment_coefficients: dict[str, float] = {}
    for name, value in zip(names, values):
        short = name.split("__", 1)[-1]
        if short.startswith("segment_"):
            segment_coefficients[short.replace("segment_", "")] = value
        elif short in NUMERIC:
            coefficients[short] = value
    payload = {
        "numeric": list(NUMERIC),
        "mean": [float(value) for value in scaler.mean_],
        "scale": [float(value) for value in scaler.scale_],
        "intercept": float(pipeline.named_steps["clf"].intercept_[0]),
        "coefficients": coefficients,
        "segment_coefficients": segment_coefficients,
        "note": "Linear contributions explain the logistic logit. The displayed score and rank come from submission.csv.",
    }
    dest.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def main() -> None:
    payload = export_logistic_params()
    print(f"Wrote {params_path()}")
    print("coefficients", {key: round(value, 3) for key, value in payload["coefficients"].items()})


if __name__ == "__main__":
    main()

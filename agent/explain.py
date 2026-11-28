"""Per-row drivers from the frozen logistic regression. The agent never refits."""

from __future__ import annotations

import json
from pathlib import Path

from agent.data import NUMERIC, project_root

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
    """Fit the notebook's calibrated logistic pipeline on the training CSV only."""
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.compose import ColumnTransformer
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler

    root = project_root()
    train_csv = train_csv or root / "data" / "energy_shifts_train.csv"
    dest = dest or params_path(root)
    train = pd.read_csv(train_csv)
    if "target" not in train.columns:
        raise ValueError("Training CSV must contain target. Do not point this at the evaluation file.")
    target = (train["target"].str.strip().str.lower() == "yes").astype(int).to_numpy()
    features = train[NUMERIC + ["segment"]]
    numeric_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, NUMERIC),
            ("cat", categorical_pipe, ["segment"]),
        ],
        sparse_threshold=0.0,
    )
    logistic = Pipeline(
        steps=[
            ("prep", preprocessor),
            ("clf", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )
    model = CalibratedClassifierCV(estimator=logistic, method="sigmoid", cv=3, ensemble=False)
    model.fit(features, target)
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

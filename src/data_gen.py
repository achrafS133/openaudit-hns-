"""Generate fictitious energy_shifts tables compatible with the Dislog / DMD challenge schema."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

SEGMENTS = ("ligne_A", "ligne_B", "ligne_C")
RANDOM_SEED = 42


def _label_row(gap: float, idle: float, load_var: float, rng: np.random.Generator) -> str:
    score = 0.42 * gap + 0.28 * idle + 0.22 * load_var + rng.normal(0, 8)
    return "yes" if score >= 52 else "no"


def build_split(n: int, split: str, prefix: str, rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    base = "2026-09-01"
    for i in range(n):
        seg = SEGMENTS[i % 3]
        gap = float(np.clip(rng.normal(45, 22), 0, 95))
        idle = float(np.clip(rng.normal(35, 18), 0, 90))
        load_var = float(np.clip(rng.normal(42, 20), 0, 95))
        target = _label_row(gap, idle, load_var, rng)
        rows.append(
            {
                "sample_id": f"{prefix}-{i + 1:04d}",
                "observation_date": base,
                "segment": seg,
                "consumption_gap_pct": round(gap, 1),
                "idle_time_pct": round(idle, 1),
                "load_variability_pct": round(load_var, 1),
                "target": target,
                "split": split,
            }
        )
    return pd.DataFrame(rows)


def generate(data_dir: Path) -> tuple[Path, Path]:
    data_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(RANDOM_SEED)
    train = build_split(1800, "train", "energy-loss", rng)
    eval_df = build_split(600, "evaluation", "energy-eval", rng)
    train_path = data_dir / "energy_shifts_train.csv"
    eval_path = data_dir / "energy_shifts_evaluation.csv"
    train.to_csv(train_path, index=False)
    eval_df.to_csv(eval_path, index=False)
    return train_path, eval_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate challenge-compatible CSV files.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data",
    )
    args = parser.parse_args()
    train_path, eval_path = generate(args.data_dir)
    print(f"Wrote {train_path} and {eval_path}")


if __name__ == "__main__":
    main()
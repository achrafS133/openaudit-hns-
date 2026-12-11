# OpenAudit-HNS — Technical specification

Dislog / DMD Mission Control: **prioritize daily energy shift audits** across `ligne_A`, `ligne_B`, and `ligne_C` using a calibrated risk score. Synthetic data; simulated target. A **person** decides what to audit; the score does not stop a line.

## Problem

- **Training:** 1,800 labeled shifts (`target` = yes/no for simulated next-shift overconsumption).
- **Evaluation:** 600 shifts with **no `target` column** — scored and ranked only.
- **Output:** `submission.csv` — `sample_id`, `score` ∈ [0, 1], `rank` 1–600, `prediction` = yes iff `score >= 0.5` (fixed threshold; no search on evaluation).

## Data layout

| Path | Role |
|------|------|
| `data/raw/energy_shifts_train.csv` | Fit, day-blocked CV, OOF metrics only |
| `data/raw/energy_shifts_evaluation.csv` | Features only; never used for fit, tune, or labeled metrics |
| `data/processed/` | Optional validated copies / fold splits (generated locally; not required in git) |
| `submission.csv` | Frozen deliverable at repo root |

## Schema

| Column | Train | Eval | Meaning |
|--------|-------|------|---------|
| `sample_id` | yes | yes | Unique per file |
| `observation_date` | yes | yes | Calendar day |
| `segment` | yes | yes | `ligne_A` / `ligne_B` / `ligne_C` |
| `consumption_gap_pct`, `idle_time_pct`, `load_variability_pct` | yes | yes | Process signals (draft semantics in `docs/product/AUDIT_PLAYBOOK.md`) |
| `target` | yes | **no** | yes = simulated overconsumption |

## Zero leakage

1. Imputers, scalers, encoders, calibration, and model selection use **training rows and within-fold train portions of day-blocked CV** only.
2. The **600-row evaluation file is never** used to compute PR-AUC, Recall@K, Precision@K, Lift@K, or to tune thresholds for the shipped submission.
3. Labeled metrics come from **`reports/cv_metrics.csv`**, **`reports/cv_metrics_flat.csv`**, and **`reports/oof_predictions.csv`** only.

## Degraded mode

- **Strict loaders** (`require_numeric_features`): reject non-numeric feature cells with `sample_id`, column, and value.
- **At predict time:** `SimpleImputer` + `OneHotEncoder(handle_unknown="ignore")` allow missing numerics and unknown segments; `data_loader` may emit **warnings** before scoring.
- Fail with clear messages; do not crash on NaN/unknown segment when scoring through the sklearn pipeline.

## Models

| Name | Type | Role |
|------|------|------|
| `dummy` | `DummyClassifier(prior)` | Baseline |
| `rule_baseline` | Deterministic heuristic score | CV comparison only (heuristic to validate with SOUBAI Zakaria) |
| `logistique_calibree` | Calibrated logistic regression | **Retained** — official `submission.csv` |
| `hist_gradient_boosting` | HistGradientBoostingClassifier | Challenger (CV only) |

No LightGBM in this repo. No automatic line shutdown. **No fabricated DH / MAD / ROI figures.**

## Ranking and audit queue

- Global rank: descending `score`, tie-break `sample_id` ascending.
- **Top-15 audit queue:** from `submission.csv` + evaluation features + frozen logistic contributions (`agent/logistic_params.json`).
- Optional **line share** on the queue head (informational).

## Metrics source of truth

- Fold metrics: `reports/cv_metrics.csv`
- Flat summary: `reports/cv_metrics_flat.csv`
- OOF scores: `reports/oof_predictions.csv` (preferred model rows for capacity / `@k` on past data)
- Absolute **K=15** ranking metrics on labeled CV folds: computed in `src/evaluate.py` (not on evaluation file)

## Agent and surfaces

- **8501** — `app.py` (ranked list, capacity, explanations)
- **8502** — `agent/dashboard.py` (tools compute; LLM routes/phrases only)
- See [docs/product/AGENT.md](AGENT.md)

## Verification

```text
python -m pytest -q
python scripts/validate_submission.py
make reproduce
```

`submission.csv` sha256 (invariant for this delivery):

`656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`
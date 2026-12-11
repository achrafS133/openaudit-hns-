# Model card — OpenAudit-HNS

Metrics below are **mean and sample std across 5 day-blocked folds** on the training file only, as stored in `reports/cv_metrics.csv`. Source: [docs/_internal/_facts.json](../_internal/_facts.json). The evaluation file is not used for fit or metrics.

## Task

Estimate the probability that `target == yes` (simulated overconsumption on the next shift) and rank evaluation shifts for audit priority. A human decides; the score does not stop a line.

## Retained model

| Field | Value |
| --- | --- |
| Name in metrics | `logistique_calibree` |
| Estimator | Logistic regression with **sigmoid calibration** (`CalibratedClassifierCV`, `cv=3`, `ensemble=False`) |
| Features | `consumption_gap_pct`, `idle_time_pct`, `load_variability_pct`, `segment` |
| Interaction `gap_x_idle` | Tested and **dropped** (displayed PR-AUC gain rounded to `-0.000`; unrounded gain not verified) |
| Threshold | **0.5** fixed (`prediction` is `yes` iff score ≥ 0.5). No threshold search |
| `random_state` | 42 |

## Cross-validation protocol

| Field | Value |
| --- | --- |
| Splitter | `TimeSeriesSplit`, `n_splits=5`, grouped by **calendar day** |
| Model selection | Keep calibrated logistic if mean **PR-AUC** is within **0.01** of the best compared model (`PR_AUC_TOLERANCE`) |
| Compared models | `dummy`, `logistique_calibree`, `hist_gradient_boosting` |

## `reports/cv_metrics.csv` — retained model (`logistique_calibree`)

| Metric | Mean | Std |
| --- | --- | --- |
| ROC-AUC | 0.884 | 0.0105 |
| PR-AUC | 0.8683 | 0.0104 |
| Brier | 0.1393 | 0.0069 |
| precision@5 | 1.0 | 0.0 |
| recall@5 | 0.1104 | 0.0042 |
| lift@5 | 2.2084 | 0.0841 |
| precision@10 | 0.98 | 0.0298 |
| recall@10 | 0.2164 | 0.0097 |
| lift@10 | 2.1639 | 0.0965 |
| precision@20 | 0.93 | 0.0247 |
| recall@20 | 0.4106 | 0.014 |
| lift@20 | 2.053 | 0.0699 |

`@10` means the top **10%** of each fold (`k = max(1, round(n * 0.10))`), not 10 rows.

## Challenger (not retained): `hist_gradient_boosting`

| Metric | Mean | Std |
| --- | --- | --- |
| PR-AUC | 0.8444 | 0.0123 |
| precision@10 | 0.96 | 0.0435 |

Retained because mean PR-AUC 0.8683 vs 0.8444 exceeds the 0.01 tolerance in favor of logistic.

## Baseline: `dummy` (`DummyClassifier`, strategy `prior`)

| Metric | Mean | Std |
| --- | --- | --- |
| PR-AUC | 0.4533 | 0.0172 |
| precision@10 | 0.4667 | 0.0471 |
| lift@10 | 1.0313 | 0.1195 |

## NDCG (not in `reports/cv_metrics.csv`)

Per-fold NDCG with gains `2^rel - 1`, then mean/std. Full values in `reports/cv_metrics_flat.csv` and `_facts.json` → `ndcg`. Example retained model: ndcg@10 mean **0.98621704225553** (std 0.02081795579896424).

## Deployment artifact

Production scoring path: `src/model.py` refit on the full training file, probabilities on the evaluation file, ranks written once to `submission.csv`. Validator: `scripts/validate_submission.py`.

## Deliberately not done

No SMOTE, no `class_weight`, no threshold search, no automatic line shutdown, evaluation file not used for metrics (see `_facts.json` → `models.deliberately_not_done`).

## Authors

- **ER-RAHOUTI Achraf** — model, calibration, tests  
- **SOUBAI Zakaria** — operational interpretation of rank-based audit (validate with playbook heuristics)
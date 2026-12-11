# Inventory (stage 2)

`src/model.py` is the scoring implementation for the app, the CLI, the agent export, and `scripts/export_cv.py`. Scores are probabilities of `yes` in `[0, 1]`. `prediction` is `yes` iff `score >= 0.5`.

Loaders (`agent/data.py` and the app) reject a non-numeric feature cell and name `sample_id`, the column, the value, and the file. The estimator still median-imputes a NaN and one-hot encodes an unknown segment with `handle_unknown="ignore"`. A frame that bypasses the loader still gets a probability in `[0, 1]`.

`src/pipeline.py` is deprecated. `app.py` and `scripts/run_cli.py` do not import it. `src/data_gen.py` is not called by the app.

## Current solution

These files are the challenge deliverable and the audit agent.

| Path | Role |
| --- | --- |
| `notebooks/solution.ipynb` | Model comparison and the file that writes `reports/cv_metrics.csv` and `submission.csv`. |
| `reports/cv_metrics.csv` | Mean and std over 5 day-blocked folds. Two-row header. |
| `submission.csv` | 600 scored evaluation rows. Ranked. Not modified in the working tree. |
| `agent/` | Deterministic tools plus an Ollama client that only routes and phrases. |
| `agent/logistic_params.json` | Frozen calibrated-logistic coefficients. The agent does not refit. |
| `agent/dashboard.py` | Streamlit chat. Reads `submission.csv` through the tools. |
| `agent/cli.py` | `python -m agent.cli` |
| `agent/eval_agent.py` | 10 fixed questions. Not executed in stage 0. |
| `tests/test_agent.py` | Agent tests. No network. With `tests/test_consistency.py`, pytest collected 30 and passed 30. |
| `docs/product/AGENT.md` | How to run the agent. |
| `docs/product/SPEC.md`, `docs/product/PLAN.md` | Challenge spec and implementation checklist. |
| `data/raw/energy_shifts_train.csv` | 1800 labeled rows. Fit and CV only. |
| `data/raw/energy_shifts_evaluation.csv` | 600 rows, no `target`. At HEAD the features are numeric. |

The notebook model is calibrated logistic regression: median impute, `StandardScaler`, one-hot `segment` with `handle_unknown="ignore"`, `LogisticRegression(max_iter=1000, random_state=42)` with no class weight, then `CalibratedClassifierCV(method="sigmoid", cv=3, ensemble=False)`. Compared with a prior dummy and a shallow `HistGradientBoostingClassifier`. Retained model: `logistique_calibree`. Scores in `submission.csv` are probabilities in `[0, 1]`. `prediction` is `yes` iff `score >= 0.5`.

`agent/explain.py` imports `src.model` and refits only on the training CSV. It refuses a file with no `target`. A fresh export matched `agent/logistic_params.json`; that file was not rewritten.

## App and CLI

| Path | Role |
| --- | --- |
| `app.py` | Shows `submission.csv`, contribution bars for the head of that ranking, the capacity curve, the line mix, and `reports/cv_metrics_flat.csv`. The manual form fits `src.model` on train only. |
| `src/model.py` | Notebook calibrated logistic regression. Cross-validation also records NDCG. |
| `src/ranking.py` | Shared cutoff `max(1, round(n * fraction))` and NDCG. |
| `src/capacity.py` | Precision, recall, lift, and the random baseline from pooled OOF rows. |
| `src/segments.py` | Mean, across folds, of each line's share of the top 10%. |
| `src/shift_explain.py` | Head of `submission.csv` with frozen contributions. Score and rank stay the file values. |
| `docs/product/AUDIT_PLAYBOOK.md` | Draft process checks for the three signals. Not model output. |
| `src/pipeline.py` | Deprecated. Old uncalibrated baseline. Not used by the app or the CLI. |
| `src/data_gen.py` | Synthetic generator. Not called by the app. Not the official CSVs. |
| `src/__init__.py` | Empty. |
| `README.md` | Install and demo for this prototype. Contains a machine-local path. |
| `scripts/run_cli.py` | Fits `src.model`. Train-only report, then scores the evaluation file with no metric. |

### What the app does now

If a train or evaluation CSV is missing, the app names the files, says to export them from Mission Control, and stops. It does not generate rows. It does not read `evaluation["target"]`. The ranked table is `submission.csv`. The manual form fits `src.model` on the train file and shows a probability in `[0, 1]` plus yes/no at 0.5, with the human-validation sentence.

`src/pipeline.py` still contains the old uncalibrated logistic regression and the rules baseline. Nothing in the app or the CLI imports it.

### `scripts/run_cli.py`

Missing official files raise an error and no rows are generated. An evaluation file that contains `target` is refused. The classification report is fit on a past slice of the train file only. The full train is then fit and applied to the evaluation file. The top 10 lines come from those scores. No metric is computed on the evaluation file.

## Reports on disk

`reports/cv_metrics_flat.csv` has one header row: `model`, `metric`, `mean`, `std`. NDCG rows (`ndcg@5`, `ndcg@10`, `ndcg@20`) are appended for all three models. They are not in `reports/cv_metrics.csv`. `reports/oof_predictions.csv` still has `fold`, `sample_id`, `segment`, `score`, `y` for `logistique_calibree` only, and that file was not rewritten in stage 2. `y` is the train target. `reports/cv_metrics.csv` was not rewritten. `dummy` and `logistique_calibree` match it at 4 decimals on the metrics it already contained. The `hist_gradient_boosting` differences are listed in `docs/_internal/_progress.md`.

Agent outputs already present: `reports/audit_dashboard_2026-11-05.html`, `reports/audit_dashboard_all.html`, `reports/devis_all.html`, `reports/devis_audit_all.pdf`.

## Stage 4

English `README.md` (root), `LICENSE` (MIT), `CITATION.cff`, and `CONTRIBUTING.md` are on `main`. Optional French: `docs/product/PERSPECTIVE.fr.md` (not a root README). The NVIDIA provider is in `agent/providers.py`. CI is still stage 5 and is not in the repository. The machine-local path was removed from `README.md`.

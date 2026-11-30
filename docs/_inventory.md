# Inventory (stage 0)

Two stacks live in the same tree. They do not score shifts the same way.

## Current solution

These files are the challenge deliverable and the audit agent.

| Path | Role |
| --- | --- |
| `solution.ipynb` | Model comparison and the file that writes `cv_metrics.csv` and `submission.csv`. |
| `cv_metrics.csv` | Mean and std over 5 day-blocked folds. Two-row header. |
| `submission.csv` | 600 scored evaluation rows. Ranked. Not modified in the working tree. |
| `agent/` | Deterministic tools plus an Ollama client that only routes and phrases. |
| `agent/logistic_params.json` | Frozen calibrated-logistic coefficients. The agent does not refit. |
| `agent/dashboard.py` | Streamlit chat. Reads `submission.csv` through the tools. |
| `agent/cli.py` | `python -m agent.cli` |
| `agent/eval_agent.py` | 10 fixed questions. Not executed in stage 0. |
| `tests/test_agent.py` | 18 tests. No network. |
| `README_agent.md` | How to run the agent. |
| `data/energy_shifts_train.csv` | 1800 labeled rows. Fit and CV only. |
| `data/energy_shifts_evaluation.csv` | 600 rows, no `target`. At HEAD the features are numeric. |

The notebook model is calibrated logistic regression: median impute, `StandardScaler`, one-hot `segment` with `handle_unknown="ignore"`, `LogisticRegression(max_iter=1000, random_state=42)` with no class weight, then `CalibratedClassifierCV(method="sigmoid", cv=3, ensemble=False)`. Compared with a prior dummy and a shallow `HistGradientBoostingClassifier`. Retained model: `logistique_calibree`. Scores in `submission.csv` are probabilities in `[0, 1]`. `prediction` is `yes` iff `score >= 0.5`.

`agent/explain.py` refits that same calibrated pipeline when someone runs `python -m agent.explain`, and only on the training CSV. It refuses a file with no `target`.

## Legacy prototype

| Path | Role |
| --- | --- |
| `app.py` | Streamlit demo. This is not the notebook model. |
| `src/pipeline.py` | Uncalibrated logistic regression used by `app.py` and `run_cli.py`. |
| `src/data_gen.py` | Synthetic generator. Not the official CSVs. |
| `src/__init__.py` | Empty. |
| `README.md` | Install and demo for this prototype. Contains a machine-local path. |
| `run_cli.py` | CLI over `src.pipeline`. Working tree and HEAD disagree (see below). |

### What `app.py` actually fits

`src/pipeline.py` `build_ml_pipeline`:

- numerics passed through, no scaler, no imputer
- `OneHotEncoder(handle_unknown="ignore")` on `segment`
- `LogisticRegression(max_iter=500, class_weight="balanced", random_state=42)`
- no `CalibratedClassifierCV`
- displayed score is `round(probability * 100, 1)`, not the `[0, 1]` submission score

`app.py` then calls `metrics(evaluation["target"], ...)`. The official evaluation file has no `target` column, so that line cannot run on the official file. If either CSV is missing, `ensure_data()` calls `src.data_gen.generate` and writes new files. The generator puts a `target` column on the evaluation split and stamps every row with `2026-09-01`. That is not the official calendar (`2026-10-31` to `2026-11-19`) and it is not the official schema.

There is also a rules baseline in `baseline_predict` (thresholds on gap, idle, and load variability). The notebook baseline is `DummyClassifier(strategy="prior")`, not those thresholds.

### `run_cli.py`

HEAD (`748b9d7`) generates data when the train CSV is missing and computes a classification report on `evaluation["target"]`.

The working tree (uncommitted) refuses missing files, refuses an evaluation file that contains `target`, and computes the classification report only on a 20% future slice of the train dates. It still fits `src.pipeline.fit_ml`, so the model is still the uncalibrated balanced logistic regression, not the notebook model.

## Reports already on disk

`reports/audit_dashboard_2026-11-05.html`, `reports/audit_dashboard_all.html`, `reports/devis_all.html`, `reports/devis_audit_all.pdf`. These are agent outputs. `reports/cv_metrics_flat.csv` and `reports/oof_predictions.csv` do not exist.

## Not part of either stack yet

No `README.fr.md`, license, citation file, CI, or NVIDIA provider.

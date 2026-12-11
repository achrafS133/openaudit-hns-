# OpenAudit-HNS

![OpenAudit-HNS — Mission Control · Energy drift ranking · Classement des dérives énergétiques](docs/img/banner.svg?v=2)

<!-- Hero: docs/img/banner.svg (dark minimal). Social: docs/img/social_preview.svg. See docs/img/README.md. -->

> **Rank every shift by audit priority, so a limited crew opens the few that matter.**

**Calibrated scoring · Rank-based audit · Explainable agent · Human-in-the-loop**

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+"></a>
  <a href="https://pandas.pydata.org/"><img src="https://img.shields.io/badge/pandas-3.1.1-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="pandas 3.1.1"></a>
  <a href="https://scikit-learn.org/"><img src="https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="scikit-learn 1.9.1"></a>
  <a href="https://streamlit.io/"><img src="https://img.shields.io/badge/Streamlit-1.67.0-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit 1.67.0"></a>
  <a href="https://docs.pytest.org/"><img src="https://img.shields.io/badge/pytest-9.2.0-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" alt="pytest 9.2.0"></a>
</p>

<p align="center">
  <a href="https://jupyter.org/"><img src="https://img.shields.io/badge/Jupyter-1.1.1-F37626?style=for-the-badge&logo=jupyter&logoColor=white" alt="Jupyter 1.1.1"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License: MIT"></a>
  <a href="https://github.com/achrafS133/openaudit-hns-/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/achrafS133/openaudit-hns-/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI" alt="CI"></a>
  <a href="https://ollama.com/"><img src="https://img.shields.io/badge/LLM-Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama"></a>
  <a href="https://build.nvidia.com/"><img src="https://img.shields.io/badge/LLM-NVIDIA%20NIM%20(optional)-76B900?style=for-the-badge&logo=nvidia&logoColor=white" alt="NVIDIA NIM"></a>
</p>

Dislog / DMD, Mission Control: detecting energy drifts. The shift files are synthetic. The target is simulated. Built by [ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/) ([GitHub](https://github.com/achrafS133)) and [SOUBAI Zakaria](https://www.linkedin.com/in/soubai-zakaria/) ([GitHub](https://github.com/zsoubai-eng)).

`KEY RESULTS` — day-blocked cross-validation (`reports/cv_metrics.csv`). `@10` means the top 10% of each test window, not 10 rows.

| Rank the top 10% by | precision@10 | recall@10 | lift@10 |
| --- | --- | --- | --- |
| Calibrated logistic — retained | **0.98** (std 0.0298) | 0.2164 (std 0.0097) | **2.1639** (std 0.0965) |
| Prior dummy baseline | 0.4667 (std 0.0471) | 0.1031 (std 0.0119) | 1.0313 (std 0.1195) |

Every number on this page is copied from [docs/_internal/_facts.json](docs/_internal/_facts.json), rebuilt from the repo files on 2026-11-30. These are cross-validation figures on past training days, not a plant trial.

[Overview](#overview) · [Why](#why-openaudit) · [Use cases](#use-cases) · [Architecture](#architecture) · [Agent](#agent) · [Data](#data-schema) · [Model](#model-and-evaluation) · [Quick start](#quick-start) · [Authors](#authors-and-roles)

Spec: [docs/product/SPEC.md](docs/product/SPEC.md) · Plan: [docs/product/PLAN.md](docs/product/PLAN.md) · Agent: [docs/product/AGENT.md](docs/product/AGENT.md) · [`AGENTS.md`](docs/product/AGENTS.md) · [`CLAUDE.md`](docs/_internal/CLAUDE.md). Diagrams: [docs/architecture/ARCHITECTURE.md](docs/architecture/ARCHITECTURE.md). French perspective: [docs/product/PERSPECTIVE.fr.md](docs/product/PERSPECTIVE.fr.md). CI: [workflow](https://github.com/achrafS133/openaudit-hns-/actions/workflows/ci.yml) ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) — pytest + `validate_submission`.

## Contents

- [Overview](#overview)
- [Why OpenAudit?](#why-openaudit)
- [Use cases](#use-cases)
- [Architecture](#architecture)
- [Agent](#agent)
- [Data schema](#data-schema)
- [Model and evaluation](#model-and-evaluation)
- [What we deliberately did NOT do](#what-we-deliberately-did-not-do)
- [Quick start](#quick-start)
- [Dashboard](#dashboard)
- [Screenshots](#screenshots)
- [Configuration](#configuration)
- [CLI](#cli)
- [Testing](#testing)
- [Project structure](#project-structure)
- [Tech stack](#tech-stack)
- [Context and vision](#context-and-vision)
- [Perspective (not shipped)](#perspective-not-shipped)
- [Design inspirations](#design-inspirations)
- [Roadmap](#roadmap)
- [Authors and roles](#authors-and-roles)
- [Contributing and license](#contributing-and-license)
- [References](#references)

`MISSION`

## Overview

A process owner cannot audit every shift. OpenAudit-HNS fits a calibrated logistic regression on the training file, scores each evaluation shift with the probability of `yes`, and writes `submission.csv` in rank order. Python tools explain a row. The language model only chooses a tool and phrases the tool JSON. A person decides. The score does not stop a line.

| Capability | Where it lives | What you can trust |
| --- | --- | --- |
| Ranked deliverable | `submission.csv` | 600 unique ids, score in `[0, 1]`, rank `1..600`, `yes` iff score `>= 0.5` |
| Calibrated probability | `src/model.py` | Sigmoid calibration, 3 inner folds, `random_state` 42 |
| Day-blocked comparison | `reports/cv_metrics.csv` | 5 folds, mean and std. Evaluation file unused |
| Rank quality | `reports/cv_metrics_flat.csv` | NDCG at the same 5%, 10%, and 20% cutoffs |
| Audit budget | `src/capacity.py` and the app slider | Pooled out-of-fold scores, 1500 rows |
| Explanation | `src/shift_explain.py`, `agent/tools.py` | Frozen coefficients. Displayed score and rank stay the file values |
| Human flag on a devis | `agent/tools.py` | A user choice overrides the stored prediction for that PDF |
| Language providers | `agent/providers.py` | Ollama by default, optional NVIDIA, rules mode if both fail |
| Savings view (illustrative) | `src/savings.py`, `pages/2_Gains_estimes.py` | User plant inputs + OOF recall; not measured plant ROI |

`RATIONALE`

## Why OpenAudit?

The notebook states the operating constraint: the industrial owner cannot audit every shift. The comparison below uses the day-blocked cross-validation in `reports/cv_metrics.csv`. `@10` means the top 10% of each test window, `k = max(1, round(n * 0.10))`, not 10 rows.

| Way of spending audit time | What this repository measures |
| --- | --- |
| Open every shift | 1800 training shifts and 600 evaluation shifts. The product exists because that list is too long to walk by hand. |
| A prior dummy (`DummyClassifier`, strategy `prior`) | precision@10 **0.4667** (std 0.0471), recall@10 **0.1031** (std 0.0119), lift@10 **1.0313** (std 0.1195) |
| Rank by the calibrated logistic score | precision@10 **0.98** (std 0.0298), recall@10 **0.2164** (std 0.0097), lift@10 **2.1639** (std 0.0965) |
| A shallower boosted tree, kept only as a challenger | precision@10 **0.96** (std 0.0435). Mean PR-AUC 0.8444, against 0.8683 for the logistic model |

The retained model is `logistique_calibree` because its mean PR-AUC stays within `0.01` of the best model (`PR_AUC_TOLERANCE`). These figures are cross-validation on past training days. They are not a plant trial.

`OPERATIONS`

## Use cases

### Monday morning

A process engineer has capacity for **60 audits**. Two readings sit side by side. They answer different questions.

**Top 10% of each cross-validation window** (`reports/cv_metrics.csv`, model `logistique_calibree`):

| Metric | Mean | Std |
| --- | --- | --- |
| precision@10 | 0.98 | 0.0298 |
| recall@10 | 0.2164 | 0.0097 |

That cutoff is 10% of a fold. It is not a count of 60 audits.

**A budget of 60 audits**, computed by `metrics_for_audit_count` in `src/capacity.py` on the 1500 pooled rows of `reports/oof_predictions.csv`. Label: **cross-validated on past OOF data**. The evaluation file is not read. 300 training shifts have no OOF row because `TimeSeriesSplit` does not score the earliest days.

| Field | Value |
| --- | --- |
| Audits / denominator | 60 / 1500 |
| Percent, k | 0.04, 60 |
| Precision, recall, lift | 1.0, 0.08823529411764706, 2.2058823529411766 |
| Random baseline precision, recall, lift | 0.4533333333333333, 0.04, 1.0 |

The same function draws the capacity curve in the app. The slider default is 150 audits, which is `cutoff_k(1500, 0.10)`. At 150 audits, still on past OOF data: precision 0.9933333333333333, recall 0.21911764705882353, lift 2.1911764705882355. That point is not the fold-mean precision@10 of 0.98.

Whether 60 audits is a realistic Monday crew is a hypothesis for SOUBAI Zakaria. The module can compute the budget. The repository does not record a timed shop-floor trial of 60 audits.

The checks a person would run on the three signals are in [docs/product/AUDIT_PLAYBOOK.md](docs/product/AUDIT_PLAYBOOK.md), validated by SOUBAI Zakaria: desk checks, field checks, and how to close an audit. It is not model output.

`SYSTEM`

## Architecture

`train.csv` feeds day-blocked cross-validation; the calibrated logistic scores the evaluation file (no metric) and writes `submission.csv`. The app (8501), the agent dashboard (8502), and `scripts/run_cli.py` read that file and never rewrite it. The LLM routes and phrases; Python tools compute. A person decides.

![Eraser render of the OpenAudit batch architecture (navy/amber `#1f4e79`/`#c47b2b`): official files, day-blocked scoring, submission.csv, surfaces on ports 8501/8502, agent tools, and the human auditor; tool logos used for stack clarity only, no partnership or endorsement](docs/img/openaudit_architecture.png)

*[Eraser workspace](https://app.eraser.io/workspace/h2NknFh4Wf4ofFw8TxvK?diagram=wjj3pfYit66H_RJy8x8P) · DSL [docs/architecture/diagrams/openaudit_architecture.eraser](docs/architecture/diagrams/openaudit_architecture.eraser) · Mermaid [docs/architecture/diagrams/architecture.mmd](docs/architecture/diagrams/architecture.mmd). Full diagram set: [docs/architecture/ARCHITECTURE.md](docs/architecture/ARCHITECTURE.md).*

`EXPLAINABILITY`

## Agent

Tools, in `agent/tools.py`: `top_k`, `explain_row`, `segment_summary`, `compare_segments`, `compare_days`, `daily_audit_plan`, `audit_dashboard`, `audit_devis_pdf`.

Each tool returns JSON computed in Python from `submission.csv` joined to the evaluation features. `explain_row` uses frozen coefficients in `agent/logistic_params.json`. It does not refit, and it does not replace the stored score or rank.

Providers (`agent/providers.py`):

| `LLM_PROVIDER` | Chain |
| --- | --- |
| unset or `ollama` | Ollama, then rules mode |
| `nvidia` | NVIDIA, then Ollama, then rules mode |
| `none` | Rules mode only (`NullProvider`) |

Routing and phrasing use temperature 0, one system message, and no stream. Inside one provider, routing is attempted and then the keyword router takes over. Rules mode uses template sentences. The answer names the provider that actually spoke, for example `[provider: ollama]` or `[provider: rules]`.

![Eraser render of the agent question-to-answer sequence: user question, keyword or LLM routing, Python tool call, grounded JSON, and phrased answer; tool logos used for stack clarity only, no partnership or endorsement](docs/img/openaudit_agent_sequence.png)

Mermaid source: [docs/architecture/diagrams/agent-sequence.mmd](docs/architecture/diagrams/agent-sequence.mmd) and [docs/architecture/diagrams/provider-chain.mmd](docs/architecture/diagrams/provider-chain.mmd) · Eraser: [workspace](https://app.eraser.io/workspace/DKdlhXlOXkj3hHQAjADt?diagram=DLA0ejHMTj1pCc1wW7u3) · DSL: [docs/architecture/diagrams/openaudit_agent_sequence.eraser](docs/architecture/diagrams/openaudit_agent_sequence.eraser).

Privacy: the NVIDIA client sends the question, the system instruction, and the tool JSON. A payload that contains the raw CSV header is refused (`Refusing to send raw CSV content to NVIDIA.`). The key stays in `.env`, which is gitignored. Model ids are read from the environment. They are not written in Python.

The fixed 10-question comparison, fallback off, is in `reports/agent_eval_providers.md`:

| Provider | Model | Grounded answers | Routing | Median latency (s) | HTTP 429 |
| --- | --- | --- | --- | --- | --- |
| none | rules | 10/10 = 100.0% | 10/10 = 100.0% | 0.003794 | 0 |
| ollama | llama3.2 | not run | not run | not run | not run |
| nvidia | router `nvidia/nemotron-3.5-bolt-e4b`; phrase `nvidia/nemotron-3.5-lightning-30b-a3b` | 10/10 = 100.0% | 10/10 = 100.0% | 18.382405 | 0 |

Ollama was not run: nothing accepted connections at `localhost:11434`. That NVIDIA run set `NVIDIA_TIMEOUT` to 120 seconds. The code default is 60. Rate limits depend on the account and the model. They are not fixed in this repository.

Longer operator notes: [docs/product/AGENT.md](docs/product/AGENT.md).

`DATA`

## Data schema

Full card: [docs/cards/DATA_CARD.md](docs/cards/DATA_CARD.md) (counts and hashes from [docs/_internal/_facts.json](docs/_internal/_facts.json)).

Column meanings for the three signals are in [docs/product/AUDIT_PLAYBOOK.md](docs/product/AUDIT_PLAYBOOK.md), validated by SOUBAI Zakaria. They are not coefficients.

| Column | Files | Meaning in this repository |
| --- | --- | --- |
| `sample_id` | train, evaluation, submission | Identifier. Unique in each file. No id is shared between train and evaluation. |
| `observation_date` | train, evaluation | Calendar day of the shift. |
| `segment` | train, evaluation | `ligne_A`, `ligne_B`, or `ligne_C`. |
| `consumption_gap_pct` | train, evaluation | Draft: the shift's consumption compared with the reference for that line, as a percent. |
| `idle_time_pct` | train, evaluation | Draft: the share of the shift spent idle or in standby, as a percent. |
| `load_variability_pct` | train, evaluation | Draft: the variation of the load during the shift, as a percent. |
| `target` | train only | `yes` = simulated overconsumption on the next shift (notebook). 811 `yes`, 989 `no`. Exact share 811/1800 = 0.45055555555555554 (45.1% at one decimal). |
| `split` | train, evaluation | `train` on all 1800 training rows. `evaluation` on all 600 evaluation rows. |
| `score` | submission | Probability of `yes`, in `[0, 1]`. Raw range `0.0018412489934901044` to `0.9964011418664943`. |
| `rank` | submission | 1 through 600. Descending score, then `sample_id` ascending on a tie. |
| `prediction` | submission | `yes` if and only if `score >= 0.5`. 283 `yes`, 317 `no`. |
| `fold`, `y` | `reports/oof_predictions.csv` | Fold index and the training target encoded for the out-of-fold score. `y` is not an evaluation label. |

Train dates run from 2026-09-01 to 2026-10-30 (60 days): ligne_A 609, ligne_B 598, ligne_C 593. Zero missing cells.

Evaluation dates run from 2026-10-31 to 2026-11-19 (20 days): ligne_A 204, ligne_B 206, ligne_C 190. There is no `target` column. Zero missing cells. Entity diagram: [docs/architecture/diagrams/schema.mmd](docs/architecture/diagrams/schema.mmd).

`submission.csv` sha256: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` (26849 bytes). `python scripts/validate_submission.py` checks the four columns, 600 rows, unique ids equal to the evaluation ids, a finite score in `[0, 1]`, the 0.5 rule, and rank order. It does not modify the file.

`MODEL`

## Model and evaluation

Full card: [docs/cards/MODEL_CARD.md](docs/cards/MODEL_CARD.md) (metrics from `reports/cv_metrics.csv` only).

Cross-validation is `TimeSeriesSplit` on calendar days, 5 folds. A day stays on one side of the cut. Each test window is after its train window. Calibration is fit only inside the past window. The evaluation file is never used to fit, tune, or compute a metric. Pipeline diagram: [docs/architecture/diagrams/ml-pipeline.mmd](docs/architecture/diagrams/ml-pipeline.mmd).

Estimators, all with `random_state` 42:

| Name | Specification |
| --- | --- |
| `dummy` | `DummyClassifier(strategy="prior")` and the same preprocessor |
| `logistique_calibree` | Median impute, `StandardScaler`, most-frequent impute and `OneHotEncoder(handle_unknown="ignore")` on `segment`, `LogisticRegression(max_iter=1000)` with no `class_weight`, then `CalibratedClassifierCV(method="sigmoid", cv=3, ensemble=False)` |
| `hist_gradient_boosting` | Same preprocessor, `HistGradientBoostingClassifier(max_depth=3, learning_rate=0.08, max_iter=150, l2_regularization=1.0)` |
| `rule_baseline` | Same preprocessor as the logistic row; ranking via a simple rule on the three signals (CV comparator only) |

On labeled folds only, `reports/cv_metrics_flat.csv` also lists `precision@k15` for comparators. Optional audit pack: `make dossier` → `reports/audit_queue_top15.*` and `reports/dossier.md` (see [docs/product/SPEC.md](docs/product/SPEC.md)).

The table below copies mean and std from `reports/cv_metrics.csv`, plus NDCG from `reports/cv_metrics_flat.csv`. NDCG is not in `reports/cv_metrics.csv`. On the shared metrics, the flat file matches `dummy` and `logistique_calibree` at 4 decimals. `hist_gradient_boosting` in the flat file differs; the gap is listed in [docs/_internal/_progress.md](docs/_internal/_progress.md) and `reports/cv_metrics.csv` was left unchanged. Cells are `mean (std)`.

| Metric | dummy | logistique_calibree | hist_gradient_boosting |
| --- | --- | --- | --- |
| roc_auc | 0.5 (0.0) | 0.884 (0.0105) | 0.8687 (0.0176) |
| pr_auc | 0.4533 (0.0172) | 0.8683 (0.0104) | 0.8444 (0.0123) |
| brier | 0.248 (0.0018) | 0.1393 (0.0069) | 0.1507 (0.014) |
| precision@5 | 0.44 (0.0365) | 1.0 (0.0) | 0.9867 (0.0298) |
| recall@5 | 0.0486 (0.0039) | 0.1104 (0.0042) | 0.1089 (0.0051) |
| lift@5 | 0.971 (0.0785) | 2.2084 (0.0841) | 2.1788 (0.1022) |
| precision@10 | 0.4667 (0.0471) | 0.98 (0.0298) | 0.96 (0.0435) |
| recall@10 | 0.1031 (0.0119) | 0.2164 (0.0097) | 0.212 (0.012) |
| lift@10 | 1.0313 (0.1195) | 2.1639 (0.0965) | 2.1197 (0.1202) |
| precision@20 | 0.4467 (0.0477) | 0.93 (0.0247) | 0.9 (0.0204) |
| recall@20 | 0.1973 (0.0219) | 0.4106 (0.014) | 0.3975 (0.0171) |
| lift@20 | 0.9865 (0.1096) | 2.053 (0.0699) | 1.9875 (0.0855) |
| ndcg@5 | 0.5219152805786005 (0.044733266369725244) | 1.0 (0.0) | 0.9897283015522713 (0.022968215973500388) |
| ndcg@10 | 0.512433387868698 (0.05406158585482954) | 0.98621704225553 (0.02081795579896424) | 0.9699638344204915 (0.0316215576540653) |
| ndcg@20 | 0.47978623227340655 (0.03737050500568691) | 0.9480917603384065 (0.02002685568917855) | 0.9240299869714483 (0.02154789237417462) |

NDCG gain is `2^rel - 1` with binary relevance. The discount at 1-based rank `i` is `log2(i + 1)`. IDCG is the ideal order of that fold, cut to the same `k`. If IDCG is 0, NDCG is 0.

`src/pipeline.py` is the old uncalibrated baseline. `app.py` and `scripts/run_cli.py` do not import it. `src/data_gen.py` is not called by the app and is not the official CSV pair.

## What we deliberately did NOT do

The notebook states these choices. The code keeps them.

- No SMOTE. The notebook says the target is not rare on this history.
- No `class_weight`.
- No threshold search. `prediction` is `yes` iff `score >= 0.5`.
- The evaluation file is never used to fit, to tune, or to compute a metric.
- The interaction `gap_x_idle` (`consumption_gap_pct * idle_time_pct`) was tested. It is kept only if the mean PR-AUC gain is at least `0.01`. The notebook displays the gain as `-0.000` after rounding to 3 decimals, and drops the feature. The unrounded gain is only what the notebook displays at that precision.
- No automatic line shutdown. The score is an audit priority. A person decides.

Human validation states: [docs/architecture/diagrams/human-validation.mmd](docs/architecture/diagrams/human-validation.mmd).

`Scored` and `Flagged` match what the software stores: a score, a rank, a prediction at 0.5, and, on a devis, an audit flag whose source is `submission` or `demande`. `Under review`, `Confirmed`, and `Dismissed` are the human path. They are not columns. SOUBAI Zakaria validates those words.

`RUN IT`

## Quick start

Create the environment once, from the repository root. Do not put a machine path in the command.

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\validate_submission.py
.\.venv\Scripts\python.exe scripts\run_cli.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501 --server.headless true
# App menu includes "Gains estimés" (pages/2_Gains_estimes.py): illustrative MAD savings from user inputs + OOF ranking.
.\.venv\Scripts\python.exe -m streamlit run agent/dashboard.py --server.port 8502 --server.headless true
```

The Makefile pins the same ports (`APP_PORT=8501`, `AGENT_PORT=8502`) and points `PY` at `.venv/Scripts/python`:

```makefile
make app
make agent
make test
make reproduce
make dossier
```

`make reproduce` runs `scripts/export_cv.py` then `scripts/validate_submission.py`.
`make dossier` runs `scripts/generate_audit_queue.py` and `scripts/generate_dossier.py` (does not rewrite `submission.csv`). It writes `reports/cv_metrics_flat.csv` and `reports/oof_predictions.csv`, compares rounded means to `reports/cv_metrics.csv`, and does **not** rewrite `submission.csv`.

On Linux and macOS, use `.venv/bin/python` instead of `.\.venv\Scripts\python.exe`. The Makefile on disk points `PY` at the Windows Scripts path.

If `data/raw/energy_shifts_train.csv` or `data/raw/energy_shifts_evaluation.csv` is missing, the app and the CLI stop and name the files. They do not generate rows. The official files are already in this repository.

`scripts/run_cli.py` in this stage exited 0. It printed a classification report on a train-only day split (1440 past days' rows / 360 future rows) and a top 10 of evaluation scores. It computed no metric on the evaluation file. The classification-report floats are that single split, not the 5-fold table above.

## Dashboard

Mission Control dark UI (shared [`ui/theme.py`](ui/theme.py), [`.streamlit/config.toml`](.streamlit/config.toml)). **`app.py`** on **8501** uses tabs: ranked `submission.csv`, driver bars, OOF capacity, line shares, CV table, manual shift. Multipage **Gains estimés** (`pages/2_Gains_estimes.py`) adds illustrative MAD savings (user inputs). **`agent/dashboard.py`** on **8502** — chat, tool tables, optional PDF. See [Screenshots](#screenshots). Regenerate PNGs: `make screenshots` (optional `requirements-dev.txt` + Playwright).

## Screenshots

Captured from local Streamlit (headless Chromium, viewport 1440×900). Ranks and metrics are **file-backed**; MAD totals on Gains estimés are **illustrative**.

| View | Figure |
| --- | --- |
| Ranked audit list | ![Mission Control — ranked submission table](docs/img/app-ranking.png) |
| Shift drivers (frozen coefficients) | ![Contribution bars for top ranks](docs/img/app-drivers.png) |
| Audit capacity (OOF, past data) | ![Capacity slider, precision/recall/lift, curve](docs/img/app-capacity.png) |
| Line share of audited top 10% | ![Per-line audit load table](docs/img/app-lines.png) |
| Day-blocked CV metrics | ![cv_metrics_flat table](docs/img/app-cv.png) |
| Manual shift (train-only score) | ![Fictitious shift form and HITL message](docs/img/app-manual.png) |
| Estimated MAD savings | ![Gains estimés — user plant assumptions](docs/img/app-savings.png) |
| Agent chat (rules / tools) | ![OpenAudit agent on port 8502](docs/img/agent-chat.png) |

## Configuration

Copy `.env.example` to `.env`. `.env` is gitignored. Leave `NVIDIA_API_KEY` empty unless you opt into NVIDIA. Do not commit the key.

| Variable | Role |
| --- | --- |
| `OLLAMA_HOST` | Default `http://localhost:11434` |
| `OLLAMA_MODEL` | Default `llama3.2` |
| `OLLAMA_TIMEOUT` | Seconds. Default 60 |
| `LLM_PROVIDER` | `ollama` (default when unset), `nvidia`, or `none` |
| `NVIDIA_API_KEY` | Bearer token. Empty in `.env.example` |
| `NVIDIA_BASE_URL` | Default `https://integrate.api.nvidia.com/v1` |
| `NVIDIA_ROUTER_MODEL` | Required for NVIDIA. Not hardcoded |
| `NVIDIA_PHRASE_MODEL` | Optional. The router model is reused when this is empty |
| `NVIDIA_TIMEOUT` | Seconds. Default 60 |
| `NVIDIA_MAX_RETRIES` | Extra attempts after HTTP 429. Default 3 |

`scripts/list_nvidia_models.py` prints model ids from `GET /v1/models` and does not print the key. This stage did not run it.

## CLI

| Command | What this stage observed |
| --- | --- |
| `python scripts/validate_submission.py` | Exit 0. `submission.csv: 600 rows, ranks and predictions match the score rule.` |
| `python scripts/run_cli.py` | Exit 0. Train-only report, 1440 / 360, then a top 10 of evaluation scores. No evaluation metric. |
| `python -m pytest -q` | 92 passed, 0 failed, ~10 seconds, Python 3.11 |
| `python -m agent.cli` | Interactive. Empty line or `quit` stops. Not run this stage, because it waits for input. |
| `python -m agent.explain` | Exports `agent/logistic_params.json` from the training file. Not run this stage, so that file was not rewritten. |
| `python -m agent.eval_agent` | Ten questions. Can call a provider. Not run this stage. The saved comparison is `reports/agent_eval_providers.md`. |
| `python scripts/export_cv.py` | Writes the flat CV file and the OOF file. Not run this stage. |
| `python scripts/list_nvidia_models.py` | Network. Not run this stage. |

## Testing

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\validate_submission.py
```

On `main`, GitHub Actions runs the same pytest and validator ([`.github/workflows/ci.yml`](.github/workflows/ci.yml); status in the hero CI badge).

92 passed on the last full run in `.venv` (Python 3.11). Tests mock `requests` and do not call Ollama or NVIDIA. Coverage includes submission contract, loaders, model scoring, savings estimator, Streamlit `AppTest` smoke, README screenshot assets, agent grounding, and provider fallbacks (`tests/`).

## Project structure

Annotated tree (tracked at this commit; see [docs/README.md](docs/README.md) for doc links):

```text
openaudit-hns-/
├── README.md, LICENSE, CITATION.cff, CONTRIBUTING.md
├── Makefile, requirements.txt, .env.example, .gitignore, .gitattributes
├── submission.csv           # protected challenge deliverable
├── app.py, pages/, ui/      # Streamlit 8501 (+ menu "Gains estimés"), shared theme
├── notebooks/               # solution.ipynb (challenge notebook)
├── src/                     # ML: model, features, CV, audit queue, savings
├── agent/                   # LLM agent tools, providers, dashboard (8502)
├── data/raw/                # official CSVs (no target on evaluation)
├── reports/                 # cv_metrics.csv (protected), flat/OOF; generated/ gitignored
├── scripts/                 # validate_submission, export_cv, run_cli, …
├── tests/, .github/
└── docs/
    ├── README.md            # documentation index
    ├── architecture/        # ARCHITECTURE.md, diagrams/
    ├── cards/               # DATA_CARD, MODEL_CARD
    ├── product/             # SPEC, PLAN, AGENT, AGENTS, playbook, PERSPECTIVE*
    ├── pitch/, img/
    └── _internal/           # _facts, _progress, CLAUDE, release notes
```

Full inventory: [docs/_internal/_inventory.md](docs/_internal/_inventory.md).

Mermaid layout (same tree as above): [docs/architecture/diagrams/repo-structure.mmd](docs/architecture/diagrams/repo-structure.mmd).

## Tech stack

Pinned in `requirements.txt`: numpy 2.4.6, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, streamlit 1.67.0, requests 2.34.2, pytest 9.2.0, fpdf2 2.9.0, jupyter 1.1.1, ipykernel 7.4.0. The notebook HTML mentions scikit-learn 1.4; this repo installs 1.9.1. NVIDIA uses `requests`; `openai` is not a dependency.

## Context and vision

H&S Group's public profile is the article [Anatomie d'une machine à acquisitions](https://www.challenge.ma/hs-group-anatomie-dune-machine-a-acquisitions-320559/). This repository reads that page as the context for a Build & Run logic: build the industrial asset, then run it. OpenAudit-HNS is the operate-and-optimize building block in that reading. It ranks energy drifts so operating time goes to the highest scores. No figure from the article is repeated here.

The CSVs in this repository are synthetic. The target is simulated. They are not an export from a plant.

### Hypotheses to validate with SOUBAI Zakaria

1. The field checklist in `docs/product/AUDIT_PLAYBOOK.md` (validated by SOUBAI Zakaria) still needs a real-plant walk-through; synthetic data does not replace that trial.
2. A Monday budget of 60 audits is a realistic crew size. The 60-audit precision on this page is a calculation on past out-of-fold rows.
3. The words Scored, Flagged, Under review, Confirmed, and Dismissed match the shop floor. Confirmed and Dismissed are not stored.
4. Ranking the head of the list is the right use of a limited crew. The 0.5 rule is the submission contract. It was not searched.
5. `ligne_A`, `ligne_B`, and `ligne_C` are the right names to brief.
6. Placing OpenAudit inside the Build & Run reading above is the right pitch for this challenge.
7. The recommended checks in `agent/tools.py` (`ACTIONS`) are acceptable process language. They are heuristics, not coefficients.

## Perspective (not shipped)

**Streaming ingestion**, **rule gates**, and **HITL on live signals** are **not shipped** in this repository (batch ranking, ports 8501/8502 only). The following is a **perspective only**, not a commitment to build.

**Future perspectives (not shipped):** *local automation* — a scheduled job (Makefile/cron/Task Scheduler) that re-runs scoring + `validate_submission`, and a one-command Docker run of the app/agent; *cloud deployment* — the same batch pipeline and Streamlit surfaces on a generic managed container runtime with CSVs and `submission.csv` in object storage (GCP Cloud Run / Cloud Storage named only as illustrations). Synthetic data, simulated target, no plant integration, no automatic line shutdown — a person decides; the LLM only routes/phrases, Python tools compute. *Local automation* and *cloud deployment* are text-only in [docs/product/PERSPECTIVE.md](docs/product/PERSPECTIVE.md) ([fr](docs/product/PERSPECTIVE.fr.md)) (no diagram assets). A generic *real-time data* extension (event source → stream processor → same scoring/ranking contract → HITL) is sketched below — [full narrative](docs/product/PERSPECTIVE.md#real-time-data-perspective-not-shipped).

![Perspective real-time pipeline (Eraser logos, illustration): Kafka, Medallion Bronze/Silver/Gold, calibrated scoring, Power BI, Streamlit 8501, agent 8502, human validation — not shipped](docs/img/perspective_realtime_pipeline_eraser.png)

![Perspective cloud GCP (Eraser logos, illustration): Scheduler, scoring job, Cloud Storage, Cloud Run for Streamlit/agent, human decision — illustrative, not deployed](docs/img/perspective_cloud_gcp_eraser.png)

*[Eraser workspace](https://app.eraser.io/workspace/NZV89msO10kMmA21q9g1) · DSL [perspective-realtime-pipeline.eraser](docs/architecture/diagrams/perspective-realtime-pipeline.eraser) · [perspective-cloud-gcp.eraser](docs/architecture/diagrams/perspective-cloud-gcp.eraser). Logos = examples, not partnerships.*

## Design inspirations

Only techniques that are implemented:

- Rank-first evaluation. Precision, recall, and lift at 5%, 10%, and 20% of each test window, plus NDCG at the same cutoffs (`src/ranking.py`).
- Calibrated scores. Sigmoid calibration with 3 inner folds, and Brier score in the CV table (`src/model.py`).

No logos. No vendor endorsement. The NVIDIA client is an optional HTTP adapter. It is not a partnership.

The writing shape of this page follows [SECOND_BRAIN](https://github.com/achrafS133/SECOND_BRAIN). That repository is a style reference, not a dependency.

## Roadmap

| Item | State |
| --- | --- |
| Calibrated logistic submission, day-blocked CV, 0.5 rule | Shipped |
| NDCG, capacity curve, line share, shift explanations | Shipped |
| Streamlit app (8501) and agent dashboard (8502) | Shipped |
| Ollama, optional NVIDIA, rules fallback | Shipped |
| Tests that do not call the network (92 passed) | Shipped |
| Field playbook + illustrative MAD savings page (`pages/2_Gains_estimes.py`) | Shipped |
| English README, MIT license, citation, code owners (`docs/product/PERSPECTIVE.fr.md` for French perspective notes) | Shipped |
| Banner, social preview, architecture SVGs under `docs/img/` | Shipped (stage 5) |
| `docs/cards/MODEL_CARD.md`, `docs/cards/DATA_CARD.md` | Shipped |
| GitHub Actions CI on `main` | Shipped (hero badge → workflow) |
| Mission Control UI + app/agent screenshots under `docs/img/` | Shipped |
| Mermaid compile with `mmdc` | Optional local step |
| Eraser cloud workspace export | Blocked: plan file limit. Committed DSL + SVG renders |
| Streaming ingestion, rule gates, HITL on live signals (complement batch ranking) | Planned. Perspective only. Not in the repository. |
| Local automation (scheduled re-scoring, one-command Docker run) | Planned. Perspective only. Not in the repository. |
| Cloud deployment (managed container runtime, object storage; GCP as illustration) | Planned. Perspective only. Not in the repository. |
| Pitch pack | Shipped under `docs/pitch/`. Stage 6 |
| Final QA, tag `v1.0.0` | Shipped (Stage 7; see `docs/_internal/RELEASE_CHECKLIST.md`) |

`TEAM`

## Authors and roles

| Name | Role | Owns | Links |
| --- | --- | --- | --- |
| ER-RAHOUTI Achraf | AI / Data Engineer | data pipeline, scoring model, LLM agent, Streamlit app, tests | [LinkedIn](https://www.linkedin.com/in/achraf-errahouti/) · [GitHub](https://github.com/achrafS133) |
| SOUBAI Zakaria | Process Engineer \| Industrial Engineering | process and domain framing, definition of energy drifts and audit priorities, operational use cases, validation of the audit logic and the human-in-the-loop workflow, field audit playbook, savings estimator (`src/savings.py`, `pages/2_Gains_estimes.py`) | [LinkedIn](https://www.linkedin.com/in/soubai-zakaria/) · [GitHub](https://github.com/zsoubai-eng) |

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md). License: [MIT](LICENSE). Copyright 2026 ER-RAHOUTI Achraf and SOUBAI Zakaria.

Citation metadata: [CITATION.cff](CITATION.cff). Code owners: `.github/CODEOWNERS` lists `@achrafS133` only.

## References

- Repository: [https://github.com/achrafS133/openaudit-hns-](https://github.com/achrafS133/openaudit-hns-)
- H&S Group article used as Build & Run context: [https://www.challenge.ma/hs-group-anatomie-dune-machine-a-acquisitions-320559/](https://www.challenge.ma/hs-group-anatomie-dune-machine-a-acquisitions-320559/)
- README style reference: [https://github.com/achrafS133/SECOND_BRAIN](https://github.com/achrafS133/SECOND_BRAIN)
- ER-RAHOUTI Achraf: [https://www.linkedin.com/in/achraf-errahouti/](https://www.linkedin.com/in/achraf-errahouti/) · [https://github.com/achrafS133](https://github.com/achrafS133)
- SOUBAI Zakaria: [https://www.linkedin.com/in/soubai-zakaria/](https://www.linkedin.com/in/soubai-zakaria/) · [https://github.com/zsoubai-eng](https://github.com/zsoubai-eng)
- Notebook statement of the target and the human decision: `notebooks/solution.ipynb`
- Metric tables: `reports/cv_metrics.csv`, `reports/cv_metrics_flat.csv`
- Provider comparison: `reports/agent_eval_providers.md`

Built by a data/AI engineer and a process engineer: where ML meets the shop floor.

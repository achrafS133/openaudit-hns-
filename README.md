# OpenAudit-HNS

![OpenAudit: Drift Radar](docs/img/banner.svg)

<!-- Hero: default minimal banner.svg; creative variant for talks/social: docs/img/banner_tech_temple.svg (see docs/img/README.md). GitHub social: social_preview.svg or social_preview_tech_temple.svg. -->

<p align="center">
  <a href="docs/img/banner_tech_temple.svg" title="Tech temple creative banner (Agent Master)">
    <img src="docs/img/banner_tech_temple.svg" alt="OpenAudit Drift Radar — tech temple creative banner" width="640" style="max-width:100%; opacity:0.95;" />
  </a>
</p>
<p align="center"><sub>Creative hero: <code>banner_tech_temple.svg</code> · Default: <code>banner.svg</code> above</sub></p>

**Calibrated scoring · Rank-based audit · Explainable agent · Human-in-the-loop**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/) [![pandas 3.1.1](https://img.shields.io/badge/pandas-3.1.1-150458?style=flat-square&logo=pandas&logoColor=white)](https://pandas.pydata.org/) [![scikit-learn 1.9.1](https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/) [![Streamlit 1.67.0](https://img.shields.io/badge/Streamlit-1.67.0-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/) [![pytest 9.2.0](https://img.shields.io/badge/pytest-9.2.0-0A9EDC?style=flat-square&logo=pytest&logoColor=white)](https://docs.pytest.org/) [![Jupyter 1.1.1](https://img.shields.io/badge/Jupyter-1.1.1-F37626?style=flat-square&logo=jupyter&logoColor=white)](https://jupyter.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE) [![Ollama](https://img.shields.io/badge/LLM-Ollama-black?style=flat-square)](https://ollama.com/) [![NVIDIA NIM](https://img.shields.io/badge/LLM-NVIDIA%20NIM%20(optional)-76B900?style=flat-square&logo=nvidia&logoColor=white)](https://build.nvidia.com/)

Dislog / DMD, Mission Control: detecting energy drifts. The shift files are synthetic. The target is simulated.

Built by [ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/) ([GitHub](https://github.com/achrafS133)) and [SOUBAI Zakaria](https://www.linkedin.com/in/soubai-zakaria/) ([GitHub](https://github.com/zsoubai-eng)).

[Overview](#overview) · [Why](#why-openaudit) · [Use cases](#use-cases) · [Architecture](#architecture) · [Agent](#agent) · [Data](#data-schema) · [Model](#model-and-evaluation) · [Quick start](#quick-start) · [Authors](#authors-and-roles)

Français: [README.fr.md](README.fr.md). Agent guide: [README_agent.md](README_agent.md). Diagrams: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

Continuous integration runs on `main` via [`.github/workflows/ci.yml`](.github/workflows/ci.yml) (pytest and `validate_submission`). No shields.io CI badge in this README until a run is verified on GitHub from your account.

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
- [Configuration](#configuration)
- [CLI](#cli)
- [Testing](#testing)
- [Project structure](#project-structure)
- [Tech stack](#tech-stack)
- [Context and vision](#context-and-vision)
- [Perspective: from ranked batch scores to real-time automation (not shipped)](#perspective-from-ranked-batch-scores-to-real-time-automation-not-shipped)
- [Design inspirations](#design-inspirations)
- [Roadmap](#roadmap)
- [Authors and roles](#authors-and-roles)
- [Contributing and license](#contributing-and-license)
- [References](#references)

## Overview

A process owner cannot audit every shift. OpenAudit-HNS fits a calibrated logistic regression on the training file, scores each evaluation shift with the probability of `yes`, and writes `submission.csv` in rank order. Python tools explain a row. The language model only chooses a tool and phrases the tool JSON. A person decides. The score does not stop a line.

| Capability | Where it lives | What you can trust |
| --- | --- | --- |
| Ranked deliverable | `submission.csv` | 600 unique ids, score in `[0, 1]`, rank `1..600`, `yes` iff score `>= 0.5` |
| Calibrated probability | `src/model.py` | Sigmoid calibration, 3 inner folds, `random_state` 42 |
| Day-blocked comparison | `cv_metrics.csv` | 5 folds, mean and std. Evaluation file unused |
| Rank quality | `reports/cv_metrics_flat.csv` | NDCG at the same 5%, 10%, and 20% cutoffs |
| Audit budget | `src/capacity.py` and the app slider | Pooled out-of-fold scores, 1500 rows |
| Explanation | `src/shift_explain.py`, `agent/tools.py` | Frozen coefficients. Displayed score and rank stay the file values |
| Human flag on a devis | `agent/tools.py` | A user choice overrides the stored prediction for that PDF |
| Language providers | `agent/providers.py` | Ollama by default, optional NVIDIA, rules mode if both fail |

Every number on this page is copied from [docs/_facts.json](docs/_facts.json), which was rebuilt from those files on 2026-11-30.

## Why OpenAudit?

The notebook states the operating constraint: the industrial owner cannot audit every shift. The comparison below uses the day-blocked cross-validation in `cv_metrics.csv`. `@10` means the top 10% of each test window, `k = max(1, round(n * 0.10))`, not 10 rows.

| Way of spending audit time | What this repository measures |
| --- | --- |
| Open every shift | 1800 training shifts and 600 evaluation shifts. The product exists because that list is too long to walk by hand. |
| A prior dummy (`DummyClassifier`, strategy `prior`) | precision@10 **0.4667** (std 0.0471), recall@10 **0.1031** (std 0.0119), lift@10 **1.0313** (std 0.1195) |
| Rank by the calibrated logistic score | precision@10 **0.98** (std 0.0298), recall@10 **0.2164** (std 0.0097), lift@10 **2.1639** (std 0.0965) |
| A shallower boosted tree, kept only as a challenger | precision@10 **0.96** (std 0.0435). Mean PR-AUC 0.8444, against 0.8683 for the logistic model |

The retained model is `logistique_calibree` because its mean PR-AUC stays within `0.01` of the best model (`PR_AUC_TOLERANCE`). These figures are cross-validation on past training days. They are not a plant trial.

## Use cases

### Monday morning

A process engineer has capacity for **60 audits**. Two readings sit side by side. They answer different questions.

**Top 10% of each cross-validation window** (`cv_metrics.csv`, model `logistique_calibree`):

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

The checks a person would run on the three signals are drafted in [docs/AUDIT_PLAYBOOK.md](docs/AUDIT_PLAYBOOK.md). That note is heuristics to validate with SOUBAI Zakaria. It is not model output.

## Architecture

Palette: `#1f4e79` and `#c47b2b`. Eraser renders (PNG) and DSL live under `docs/img/` and `docs/diagrams/openaudit_*.eraser`; tool logos clarify the OpenAudit stack. Mermaid in [docs/diagrams/](docs/diagrams/) remains editable source.

![Batch ranking, submission, surfaces, agent, and human validation (Eraser tool logos for stack clarity)](docs/img/openaudit_architecture.png)

Mermaid source: [docs/diagrams/architecture.mmd](docs/diagrams/architecture.mmd) · Eraser: [workspace](https://app.eraser.io/workspace/h2NknFh4Wf4ofFw8TxvK?diagram=wjj3pfYit66H_RJy8x8P) · DSL: [docs/diagrams/openaudit_architecture.eraser](docs/diagrams/openaudit_architecture.eraser)

```mermaid
flowchart TD
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    subgraph sources [Official files]
        trainCsv["energy_shifts_train.csv"]
        evalCsv["energy_shifts_evaluation.csv"]
    end

    subgraph scoring [Scoring]
        folds["TimeSeriesSplit, 5 folds, by day"]
        retained["Calibrated logistic regression"]
        rankStep["Rank by descending score"]
    end

    subgraph deliverable [Deliverable]
        submission["submission.csv"]
    end

    subgraph surfaces [Surfaces]
        app["Streamlit app, port 8501"]
        dash["Agent dashboard, port 8502"]
        cli["run_cli.py"]
    end

    subgraph agentBox [Agent]
        llm["LLM routes and phrases"]
        tools["Python tools compute numbers"]
    end

    human["Human auditor"]

    trainCsv -->|"fit and cross-validation only"| folds
    folds -->|"keep if mean PR-AUC is within 0.01"| retained
    evalCsv -->|"score only, no metric"| retained
    retained -->|"probability of yes"| rankStep
    rankStep -->|"sample_id, score, rank, prediction"| submission
    submission -->|"read, do not rewrite"| app
    submission -->|"read, do not rewrite"| dash
    trainCsv -->|"train-only day split"| cli
    evalCsv -->|"top 10 scores, no metric"| cli
    dash -->|"question"| llm
    llm -->|"tool name"| tools
    tools -->|"JSON"| llm
    tools -->|"read scores"| submission
    app -->|"ranked list"| human
    dash -->|"explanation"| human
    human -->|"human decides"| app

    class trainCsv,evalCsv,submission,tools,folds navy
    class retained,rankStep,app,dash,cli,llm,human amber
```

The scoring path, the provider chain, the schema, and the human states are in the sections below and in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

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

![Agent question-to-answer sequence (Eraser tool logos for stack clarity)](docs/img/openaudit_agent_sequence.png)

Mermaid source: [docs/diagrams/agent-sequence.mmd](docs/diagrams/agent-sequence.mmd) · Eraser: [workspace](https://app.eraser.io/workspace/DKdlhXlOXkj3hHQAjADt?diagram=DLA0ejHMTj1pCc1wW7u3) · DSL: [docs/diagrams/openaudit_agent_sequence.eraser](docs/diagrams/openaudit_agent_sequence.eraser)

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'actorBkg': '#1f4e79', 'actorTextColor': '#ffffff', 'actorBorder': '#1f4e79', 'signalColor': '#c47b2b', 'signalTextColor': '#1f4e79'}}}%%
sequenceDiagram
    autonumber
    actor Auditor
    participant Dash as Dashboard
    participant Agent as answer
    participant Provider as LLM provider
    participant Tool as Python tool

    Auditor->>Dash: question
    Dash->>Agent: answer question
    Agent->>Provider: route at temperature 0
    alt provider unavailable
        Agent->>Agent: next provider, or keyword router
    end
    Provider-->>Agent: tool name and arguments
    Agent->>Tool: execute
    Tool-->>Agent: JSON computed in Python
    Agent->>Provider: phrase from that JSON
    Provider-->>Agent: sentence
    Agent->>Agent: drop numbers absent from the JSON
    Agent-->>Dash: sentence and provider notice
    Dash-->>Auditor: text, table, optional PDF
```

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'lineColor': '#c47b2b'}}}%%
flowchart TD
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    question["Question"]
    selected{"LLM_PROVIDER"}
    nvidia["NvidiaProvider"]
    ollama["OllamaProvider"]
    rules["NullProvider, rules mode"]
    tool["Python tool"]
    phrase["Phrase from the tool JSON"]
    guard["Drop numbers absent from the JSON"]

    question --> selected
    selected -->|"nvidia"| nvidia
    selected -->|"ollama, or unset"| ollama
    selected -->|"none"| rules
    nvidia -->|"unavailable"| ollama
    ollama -->|"unavailable"| rules
    nvidia -->|"temperature 0"| tool
    ollama -->|"temperature 0"| tool
    rules -->|"keyword router"| tool
    tool -->|"JSON"| phrase
    phrase --> guard

    class question,selected,rules,tool,guard navy
    class nvidia,ollama,phrase amber
```

Privacy: the NVIDIA client sends the question, the system instruction, and the tool JSON. A payload that contains the raw CSV header is refused (`Refusing to send raw CSV content to NVIDIA.`). The key stays in `.env`, which is gitignored. Model ids are read from the environment. They are not written in Python.

The fixed 10-question comparison, fallback off, is in `reports/agent_eval_providers.md`:

| Provider | Model | Grounded answers | Routing | Median latency (s) | HTTP 429 |
| --- | --- | --- | --- | --- | --- |
| none | rules | 10/10 = 100.0% | 10/10 = 100.0% | 0.003794 | 0 |
| ollama | llama3.2 | not run | not run | not run | not run |
| nvidia | router `nvidia/nemotron-3.5-bolt-e4b`; phrase `nvidia/nemotron-3.5-lightning-30b-a3b` | 10/10 = 100.0% | 10/10 = 100.0% | 18.382405 | 0 |

Ollama was not run: nothing accepted connections at `localhost:11434`. That NVIDIA run set `NVIDIA_TIMEOUT` to 120 seconds. The code default is 60. Rate limits depend on the account and the model. They are not fixed in this repository.

Longer operator notes: [README_agent.md](README_agent.md).

## Data schema

Full card: [docs/DATA_CARD.md](docs/DATA_CARD.md) (counts and hashes from [docs/_facts.json](docs/_facts.json)).

Column meanings for the three signals are the draft in [docs/AUDIT_PLAYBOOK.md](docs/AUDIT_PLAYBOOK.md), for SOUBAI Zakaria to validate. They are not coefficients.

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

Evaluation dates run from 2026-10-31 to 2026-11-19 (20 days): ligne_A 204, ligne_B 206, ligne_C 190. There is no `target` column. Zero missing cells.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#1f4e79', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#1f4e79', 'lineColor': '#c47b2b'}}}%%
erDiagram
    TRAIN {
        string sample_id
        string observation_date
        string segment
        float consumption_gap_pct
        float idle_time_pct
        float load_variability_pct
        string target
        string split
    }
    EVALUATION {
        string sample_id
        string observation_date
        string segment
        float consumption_gap_pct
        float idle_time_pct
        float load_variability_pct
        string split
    }
    SUBMISSION {
        string sample_id
        float score
        int rank
        string prediction
    }
    OOF_PREDICTIONS {
        int fold
        string sample_id
        string segment
        float score
        int y
    }
    TRAIN ||--o{ OOF_PREDICTIONS : "day-blocked folds"
    EVALUATION ||--|| SUBMISSION : "same sample_id"
```

`submission.csv` sha256: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` (26849 bytes). `python scripts/validate_submission.py` checks the four columns, 600 rows, unique ids equal to the evaluation ids, a finite score in `[0, 1]`, the 0.5 rule, and rank order. It does not modify the file.

## Model and evaluation

Full card: [docs/MODEL_CARD.md](docs/MODEL_CARD.md) (metrics from `cv_metrics.csv` only).

Cross-validation is `TimeSeriesSplit` on calendar days, 5 folds. A day stays on one side of the cut. Each test window is after its train window. Calibration is fit only inside the past window. The evaluation file is never used to fit, tune, or compute a metric.

```mermaid
flowchart TD
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    days["Train rows ordered by day"]
    split["TimeSeriesSplit, n_splits 5"]
    dummy["DummyClassifier, strategy prior"]
    logistic["Calibrated logistic, sigmoid, 3 inner folds"]
    boosting["HistGradientBoosting, max_depth 3"]
    compare["Mean PR-AUC across the 5 folds"]
    keep["Retain logistique_calibree"]
    full["Fit on the full train file"]
    scored["Score the evaluation file"]
    yesNode["prediction yes"]
    noNode["prediction no"]

    days -->|"a day is not split"| split
    split --> dummy
    split --> logistic
    split --> boosting
    dummy --> compare
    logistic --> compare
    boosting --> compare
    compare -->|"within 0.01 of the best PR-AUC"| keep
    keep -->|"all training rows"| full
    full -->|"no metric on evaluation"| scored
    scored -->|"score greater than or equal to 0.5"| yesNode
    scored -->|"score below 0.5"| noNode

    class days,split,dummy,boosting,compare,scored navy
    class logistic,keep,full,yesNode,noNode amber
```

Estimators, all with `random_state` 42:

| Name | Specification |
| --- | --- |
| `dummy` | `DummyClassifier(strategy="prior")` and the same preprocessor |
| `logistique_calibree` | Median impute, `StandardScaler`, most-frequent impute and `OneHotEncoder(handle_unknown="ignore")` on `segment`, `LogisticRegression(max_iter=1000)` with no `class_weight`, then `CalibratedClassifierCV(method="sigmoid", cv=3, ensemble=False)` |
| `hist_gradient_boosting` | Same preprocessor, `HistGradientBoostingClassifier(max_depth=3, learning_rate=0.08, max_iter=150, l2_regularization=1.0)` |

The table below copies mean and std from `cv_metrics.csv`, plus NDCG from `reports/cv_metrics_flat.csv`. NDCG is not in `cv_metrics.csv`. On the shared metrics, the flat file matches `dummy` and `logistique_calibree` at 4 decimals. `hist_gradient_boosting` in the flat file differs; the gap is listed in [docs/_progress.md](docs/_progress.md) and `cv_metrics.csv` was left unchanged. Cells are `mean (std)`.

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

`src/pipeline.py` is the old uncalibrated baseline. `app.py` and `run_cli.py` do not import it. `src/data_gen.py` is not called by the app and is not the official CSV pair.

## What we deliberately did NOT do

The notebook states these choices. The code keeps them.

- No SMOTE. The notebook says the target is not rare on this history.
- No `class_weight`.
- No threshold search. `prediction` is `yes` iff `score >= 0.5`.
- The evaluation file is never used to fit, to tune, or to compute a metric.
- The interaction `gap_x_idle` (`consumption_gap_pct * idle_time_pct`) was tested. It is kept only if the mean PR-AUC gain is at least `0.01`. The notebook displays the gain as `-0.000` after rounding to 3 decimals, and drops the feature. The unrounded gain is **not verified** outside that display.
- No automatic line shutdown. The score is an audit priority. A person decides.

```mermaid
stateDiagram-v2
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    [*] --> Scored
    Scored --> Flagged: score at least 0.5, or the user asks for an audit
    Flagged --> UnderReview: a person opens the shift
    UnderReview --> Confirmed: the person confirms the drift
    UnderReview --> Dismissed: the person dismisses the flag
    Confirmed --> [*]
    Dismissed --> [*]

    class Scored,Flagged navy
    class UnderReview,Confirmed,Dismissed amber
```

`Scored` and `Flagged` match what the software stores: a score, a rank, a prediction at 0.5, and, on a devis, an audit flag whose source is `submission` or `demande`. `Under review`, `Confirmed`, and `Dismissed` are the human path. They are not columns. SOUBAI Zakaria validates those words.

## Quick start

Stage 4 ran the validator, `run_cli.py`, and pytest inside the existing `.venv` (Python 3.11.9). It did not start Streamlit. `make` is not installed in that Windows session, so the `make` targets were not executed. Linux and macOS commands were not run on this machine: **not verified**.

Create the environment once, from the repository root. Do not put a machine path in the command.

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\validate_submission.py
.\.venv\Scripts\python.exe run_cli.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501 --server.headless true
.\.venv\Scripts\python.exe -m streamlit run agent/dashboard.py --server.port 8502 --server.headless true
```

The Makefile pins the same ports (`APP_PORT=8501`, `AGENT_PORT=8502`) and points `PY` at `.venv/Scripts/python`:

```makefile
make app
make agent
make test
make reproduce
```

`make reproduce` runs `scripts/export_cv.py` then `scripts/validate_submission.py`. It writes `reports/cv_metrics_flat.csv` and `reports/oof_predictions.csv`, compares rounded means to `cv_metrics.csv`, and does **not** rewrite `submission.csv`.

Linux and macOS, not run here:

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/validate_submission.py
.venv/bin/python run_cli.py
.venv/bin/python -m pytest -q
.venv/bin/python -m streamlit run app.py --server.port 8501 --server.headless true
.venv/bin/python -m streamlit run agent/dashboard.py --server.port 8502 --server.headless true
```

The Makefile on disk uses the Windows virtualenv path, so `make app` on Linux is not the command above.

If `data/energy_shifts_train.csv` or `data/energy_shifts_evaluation.csv` is missing, the app and the CLI stop and name the files. They do not generate rows. The official files are already in this repository.

`run_cli.py` in this stage exited 0. It printed a classification report on a train-only day split (1440 past days' rows / 360 future rows) and a top 10 of evaluation scores. It computed no metric on the evaluation file. The classification-report floats are that single split, not the 5-fold table above.

## Dashboard

Two Streamlit pages. Ports come from the Makefile. Screenshots were **not captured** in this stage. The image links are the slots under `docs/img/`. The PNG files are not in the repository yet.

| Page | Port | What it shows |
| --- | --- | --- |
| `app.py` | 8501 | `submission.csv` in rank order, without rewriting it |
| `app.py` | 8501 | Contribution bars for at most the first 10 ranks, from frozen coefficients |
| `app.py` | 8501 | Capacity slider and curve from `reports/oof_predictions.csv`, captioned as past data |
| `app.py` | 8501 | Mean per-fold line share of the top 10% |
| `app.py` | 8501 | `reports/cv_metrics_flat.csv` |
| `app.py` | 8501 | Manual shift form. Probability in `[0, 1]`, yes/no at 0.5, human-validation sentence |
| `agent/dashboard.py` | 8502 | Chat. Tool rows, and a PDF download when a devis was written |

![Ranked submission, port 8501. Not captured.](docs/img/app-ranking.png)

![Contribution bars. Not captured.](docs/img/app-drivers.png)

![Capacity curve. Not captured.](docs/img/app-capacity.png)

![Line share. Not captured.](docs/img/app-lines.png)

![Cross-validation table. Not captured.](docs/img/app-cv.png)

![Manual shift form. Not captured.](docs/img/app-manual.png)

![Agent chat, port 8502. Not captured.](docs/img/agent-chat.png)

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
| `python run_cli.py` | Exit 0. Train-only report, 1440 / 360, then a top 10 of evaluation scores. No evaluation metric. |
| `python -m pytest -q` | 68 passed, 0 failed, 9.32 seconds, Python 3.11.9 |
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

On `main`, GitHub Actions runs the same pytest and validator ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)). No CI badge in the hero row.

68 passed, 0 failed (stage 4 baseline on Python 3.11.9). The tests mock `requests`. They do not open a socket to Ollama or NVIDIA.

Extended red-team table. Expectations are the assertions in `tests/`.

| Case | Expected | Test |
| --- | --- | --- |
| Missing feature column on a score call | `ValueError` naming `consumption_gap_pct` | `test_missing_column_raises` |
| Missing column in the audit loader | `ValueError` naming the column | `test_loader_names_missing_column` |
| Non-numeric cell | `ValueError` names `sample_id`, the column, the value, and the file | `test_loader_names_non_numeric_cell` |
| NaN numeric, or an unknown segment, passed to the estimator | Finite score in `[0, 1]`. Unknown segment uses `handle_unknown="ignore"` | `test_model_accepts_nan_and_unknown_segment` |
| All-zero features | Finite score in `[0, 1]` | `test_all_zeros_score_is_finite` |
| Evaluation file contains `target` | `ValueError`: unexpected file | `load_shift_tables` |
| Official CSV missing | The message names the files and says nothing is generated | `missing_official_message` |
| Official `submission.csv` | Validator exits 0 | `test_validate_submission_accepts_official_file` |
| Illegal submission (score outside `[0, 1]`) | Validator exits non-zero | `test_validate_submission_rejects_tiny_frame` |
| Unknown sample, bad date, unknown segment, unknown tool | The tool returns an `error` | `test_unknown_inputs_return_error` |
| A number in the model sentence that is not in the tool JSON | The sentence is replaced by the template | `test_agent_discards_ungrounded_llm_answer` |
| Ollama is down | Rules mode | `test_agent_falls_back_when_ollama_is_down` |
| NVIDIA key missing | No HTTP call | `test_missing_key_does_not_call_the_network` |
| `NVIDIA_ROUTER_MODEL` empty | The error names that variable | `test_missing_router_model_names_the_variable` |
| `NVIDIA_PHRASE_MODEL` empty | The router model is reused | `test_phrase_model_falls_back_to_the_router` |
| HTTP 429, then success | The client backs off and retries | `test_429_then_success_backs_off` |
| NVIDIA and Ollama both fail | Rules mode | `test_nvidia_and_ollama_failure_uses_rules` |
| `LLM_PROVIDER=none` | Both model clients are skipped | `test_rules_mode_skips_both_models` |
| Refit of `src.model` on train, scored on evaluation | Matches `submission.csv` scores and rank order | `test_refit_matches_submission` |

## Project structure

```text
app.py                         Streamlit audit list, capacity, manual form. Port 8501.
run_cli.py                     Train-only day-split report, then evaluation top 10. No evaluation metric.
solution.ipynb                 Model comparison. Writes cv_metrics.csv and submission.csv.
cv_metrics.csv                 Mean and std over 5 day-blocked folds.
submission.csv                 600 ranked evaluation scores. Do not edit.
requirements.txt               Pinned versions.
Makefile                       APP_PORT 8501, AGENT_PORT 8502. Windows PY path.
.env.example                   Empty NVIDIA_API_KEY. Copy to .env. .env is gitignored.
LICENSE                        MIT, 2026, both authors.
CITATION.cff                   Both authors. website is LinkedIn.
CONTRIBUTING.md                Checks and commit rules.
README.md                      This page.
README.fr.md                   French equivalent.
README_agent.md                Agent operator guide.
agent/agent.py                 Route, execute, phrase, drop ungrounded numbers.
agent/providers.py             Ollama, NVIDIA, rules mode.
agent/tools.py                 Deterministic audit tools.
agent/dashboard.py             Streamlit chat. Port 8502.
agent/cli.py                   python -m agent.cli
agent/explain.py               Frozen logistic contributions.
agent/eval_agent.py            Ten fixed questions.
agent/logistic_params.json     Frozen coefficients. The agent does not refit.
agent/llm.py                   Local Ollama client.
src/model.py                   Calibrated logistic used by the app, CLI, agent export, and CV export.
src/ranking.py                 Cutoff k and NDCG.
src/capacity.py                Audit budget on pooled OOF scores.
src/segments.py                Mean per-fold line share of the top 10%.
src/shift_explain.py           Head of submission.csv with contributions.
src/pipeline.py                Deprecated. Not imported by the app or the CLI.
src/data_gen.py                Local generator. Not called by the app. Not the official CSVs.
scripts/validate_submission.py Submission contract. Does not rewrite the file.
scripts/export_cv.py           Flat metrics and OOF file.
scripts/list_nvidia_models.py  Prints NVIDIA model ids. Does not print the key.
data/energy_shifts_train.csv   1800 labeled rows. Fit and CV only.
data/energy_shifts_evaluation.csv  600 rows. No target.
reports/cv_metrics_flat.csv    Flat metrics, including NDCG.
reports/oof_predictions.csv    1500 out-of-fold rows for the retained model.
reports/agent_eval_providers.md  Provider comparison. Fallback off.
docs/AUDIT_PLAYBOOK.md         Draft process checks for SOUBAI Zakaria.
docs/ARCHITECTURE.md           Diagram notes.
docs/diagrams/*.mmd            Mermaid source of truth.
docs/_facts.json               Numbers used on this page.
docs/_progress.md              Stage log.
tests/                         pytest. No network.
.github/CODEOWNERS             @achrafS133 only.
.github/ISSUE_TEMPLATE/        Minimal issue template.
.github/PULL_REQUEST_TEMPLATE.md
```

## Tech stack

Pinned in `requirements.txt`:

| Package | Pin |
| --- | --- |
| numpy | 2.4.6 |
| pandas | 3.1.1 |
| scikit-learn | 1.9.1 |
| matplotlib | 3.11.2 |
| streamlit | 1.67.0 |
| requests | 2.34.2 |
| pytest | 9.2.0 |
| fpdf2 | 2.9.0 |
| jupyter | 1.1.1 |
| ipykernel | 7.4.0 |

The notebook HTML mentions scikit-learn 1.4. This environment installed 1.9.1. The boosting gap between `cv_metrics.csv` and the flat export was not re-checked under 1.4. The `openai` package is not a dependency. NVIDIA uses `requests`.

## Context and vision

H&S Group's public profile is the article [Anatomie d'une machine à acquisitions](https://www.challenge.ma/hs-group-anatomie-dune-machine-a-acquisitions-320559/). This repository reads that page as the context for a Build & Run logic: build the industrial asset, then run it. OpenAudit-HNS is the operate-and-optimize building block in that reading. It ranks energy drifts so operating time goes to the highest scores. No figure from the article is repeated here. Those figures are **not verified** in `docs/_facts.json`.

The CSVs in this repository are synthetic. The target is simulated. They are not an export from a plant.

### Hypotheses to validate with SOUBAI Zakaria

1. The three signal checks in `docs/AUDIT_PLAYBOOK.md` match how a process engineer opens a shift.
2. A Monday budget of 60 audits is a realistic crew size. The 60-audit precision on this page is a calculation on past out-of-fold rows.
3. The words Scored, Flagged, Under review, Confirmed, and Dismissed match the shop floor. Confirmed and Dismissed are not stored.
4. Ranking the head of the list is the right use of a limited crew. The 0.5 rule is the submission contract. It was not searched.
5. `ligne_A`, `ligne_B`, and `ligne_C` are the right names to brief.
6. Placing OpenAudit inside the Build & Run reading above is the right pitch for this challenge.
7. The recommended checks in `agent/tools.py` (`ACTIONS`) are acceptable process language. They are heuristics, not coefficients.

## Perspective: from ranked batch scores to real-time automation (not shipped)

**Perspective (not shipped).** This section is a forward view. It does not describe code in the repository today.

OpenAudit-HNS today is **batch**: train on `energy_shifts_train.csv`, score the evaluation file, rank into `submission.csv`, review in the Streamlit app on port 8501, and ask the agent about rows from that file on port 8502. There is no live tag stream, no message bus, and no OPC/SCADA connector in this repo. The LLM routes tools and phrases answers; it does not compute scores or ranks.

Industrial monitoring often moves from **periodic shift review** toward **event-driven triage**: ingest signals as they arrive, apply rules or models, and surface exceptions while a human still confirms or dismisses them. This project is the **ranking and explainability layer** on top of frozen shift files: calibrated probabilities, audit priority, deterministic explanations, and human-in-the-loop flags on devis. A plausible next step—outside this repository—is streaming ingestion, rule gates, and HITL checkpoints that call the same scoring and explanation tools on each new window, without removing the person from the decision.

That path carries risks this challenge already names: the CSVs are **synthetic**, the target is **simulated**, and model drift on real plant data is **not verified** here. Faster alerts only help if domain checks stay trustworthy. **SOUBAI Zakaria** frames energy drifts, audit priorities, and the words of the human path; the playbook in `docs/AUDIT_PLAYBOOK.md` remains **heuristics to validate with him**, not model output. Pairing batch ranking with real-time automation is complementary: ML narrows where to look; process engineering decides what to stop, fix, or dismiss on the shop floor.

### Reference architecture (prior work — real-time campus platform, ER-RAHOUTI Achraf)

**Not shipped in [openaudit-hns-](https://github.com/achrafS133/openaudit-hns-).** A separate **smart campus energy** platform from prior work (Master SDIA, UM6P / UMI): digital twin, end-to-end MLOps, and **real-time IoT ingestion**. Machine text from the named image-only PDF alone is **not verified** here; architecture terms below are documented in `docs/REALTIME_ARCHITECTURE_BRIDGE.md` from a readable sibling export (`main.pdf`) with **sameness to the named file not verified**—cross-checked section names (*Introduction Générale*, *Chapitre 2 — État de l’Art*, *Chapitre 3 — Architecture*).

| Prior work real-time stack (report) | In this repository today |
| --- | --- |
| MQTT, EMQX, Apache Kafka, Medallion (Bronze/Silver/Gold), PySpark, MinIO | Absent (`requirements.txt` has no streaming stack) |
| LightGBM forecast, Isolation Forest, MLflow, FastAPI serving | Absent (calibrated **logistic regression** on shift CSVs) |
| Prometheus, Grafana, Power BI, React portail, LangGraph RAG assistant | Absent (Streamlit 8501, agent 8502, Ollama/NVIDIA/rules) |
| Décideurs and ops users via BI / Command Center | Human auditor on ranked `submission.csv` |

A plausible complement—not a merge today—would wire **event-driven ingestion** (Kafka/MQTT in that prior design) to the **same ranking and explanation contract** OpenAudit already ships: refresh scores on each new shift window, route exceptions through **human-in-the-loop** confirm/dismiss, and keep **SOUBAI Zakaria** as validator for any shop-floor wording. Diagram: `docs/diagrams/realtime-openaudit-bridge.mmd`.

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
| Tests that do not call the network (68 passed) | Shipped |
| Bilingual README, MIT license, citation, code owners | Shipped |
| Banner, social preview, architecture SVGs under `docs/img/` | Shipped (stage 5) |
| `docs/MODEL_CARD.md`, `docs/DATA_CARD.md` | Shipped |
| GitHub Actions CI on `main` | Shipped. No shields.io badge |
| App and agent screenshots under `docs/img/` | Not captured |
| Mermaid compile with `mmdc` | Not verified |
| Eraser cloud workspace export | Blocked: plan file limit. Committed DSL + SVG renders |
| Streaming ingestion, rule gates, HITL on live signals (complement batch ranking) | Planned. Perspective only. Not in the repository. |
| Pitch pack | Planned. Stage 6 |
| Final QA, tag | Planned. Stage 7. Not started |

## Authors and roles

| Name | Role | Owns | Links |
| --- | --- | --- | --- |
| ER-RAHOUTI Achraf | AI / Data Engineer | data pipeline, scoring model, LLM agent, Streamlit app, tests | [LinkedIn](https://www.linkedin.com/in/achraf-errahouti/) · [GitHub](https://github.com/achrafS133) |
| SOUBAI Zakaria | Process Engineer \| Industrial Engineering | process and domain framing, definition of energy drifts and audit priorities, operational use cases, validation of the audit logic and the human-in-the-loop workflow | [LinkedIn](https://www.linkedin.com/in/soubai-zakaria/) · [GitHub](https://github.com/zsoubai-eng) |

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md). License: [MIT](LICENSE). Copyright 2026 ER-RAHOUTI Achraf and SOUBAI Zakaria.

Citation metadata: [CITATION.cff](CITATION.cff). Code owners: `.github/CODEOWNERS` lists `@achrafS133` only.

## References

- Repository: [https://github.com/achrafS133/openaudit-hns-](https://github.com/achrafS133/openaudit-hns-)
- H&S Group article used as Build & Run context: [https://www.challenge.ma/hs-group-anatomie-dune-machine-a-acquisitions-320559/](https://www.challenge.ma/hs-group-anatomie-dune-machine-a-acquisitions-320559/)
- README style reference: [https://github.com/achrafS133/SECOND_BRAIN](https://github.com/achrafS133/SECOND_BRAIN)
- ER-RAHOUTI Achraf: [https://www.linkedin.com/in/achraf-errahouti/](https://www.linkedin.com/in/achraf-errahouti/) · [https://github.com/achrafS133](https://github.com/achrafS133)
- SOUBAI Zakaria: [https://www.linkedin.com/in/soubai-zakaria/](https://www.linkedin.com/in/soubai-zakaria/) · [https://github.com/zsoubai-eng](https://github.com/zsoubai-eng)
- Notebook statement of the target and the human decision: `solution.ipynb`
- Metric tables: `cv_metrics.csv`, `reports/cv_metrics_flat.csv`
- Provider comparison: `reports/agent_eval_providers.md`

Built by a data/AI engineer and a process engineer: where ML meets the shop floor.

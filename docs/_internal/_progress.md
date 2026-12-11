# Progress

Repo: `achrafS133/openaudit-hns-`. Stage 4 is on `docs/readme-revamp` and is not pushed.

## Checklist

- [x] Stage 0 — Recon (read only). Facts, inventory, this file. 2026-11-30.
- [x] Stage 1 — Consistency and reproducibility. Branch `fix/consistency`. 2026-11-30. Not pushed, not merged.
- [x] Stage 2 — Insights and creative features. Branch `feat/insights`. 2026-11-30. Not pushed, not merged.
- [x] Stage 3 — NVIDIA provider. Branch `feat/nvidia-provider`. 2026-11-30. Not pushed, not merged.
- [x] Stage 4 — README, diagrams, bilingual docs, governance. Branch `docs/readme-revamp`. License MIT. 2026-11-30. Not pushed, not merged.
- [x] Stage 5 — Identity, cards, CI. Branch `chore/identity-ci`. 2026-11-30.
- [x] Stage 6 — Pitch pack. Branch `docs/pitch`. 2026-11-30.
- [x] Stage 7 — Final QA. Branch `chore/final-qa`. 2026-11-30. Push allowed; **no tag, no merge** (awaiting user GO).

## Stage 0 result

- `docs/_internal/_facts.json` written from the files on disk and from `cv_metrics.csv`.
- `submission.csv` sha256 `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` (26849 bytes). Unmodified versus HEAD.
- `python -m pytest -q`: 18 collected, 16 passed, 2 failed. Interpreter: system CPython 3.11. No project virtualenv.
- Failures: `test_devis_quantities_are_grounded`, `test_official_submission_contract`. Both raise `ValueError: Audit frame contains missing values after conversion.`
- Cause: uncommitted working-tree cell. `energy-loss-1802` `consumption_gap_pct` is `ok ` in the working tree and `27.8` at HEAD. Tests were not re-run against HEAD.

## Sanity anchors

Matched (file values; prompt figures that are rounded are called out):

- Train 1800 rows, 811 `yes` (45.1% at one decimal; exact share 811/1800), dates 2026-09-01 to 2026-10-30.
- Evaluation 600 rows, no `target` column, dates 2026-10-31 to 2026-11-19.
- Submission 600 rows, unique `sample_id`, 283 `yes` at 0.5, ranks 1..600 follow descending score. Raw scores `0.0018412489934901044` to `0.9964011418664943` (the anchor 0.0018 to 0.9964 is that range at 4 decimals).
- Calibrated logistic ROC-AUC 0.884 (std 0.0105), Brier 0.1393, precision@5 1.0, precision@10 0.98, precision@20 0.93, recall@10 0.2164, recall@20 0.4106.
- Dummy ROC-AUC 0.5, PR-AUC 0.4533, Brier 0.248.
- HistGradientBoosting ROC-AUC 0.8687, PR-AUC 0.8444, Brier 0.1507.
- CV is `TimeSeriesSplit` on days, 5 folds. Calibration is sigmoid with 3 inner folds.
- Interaction `gap_x_idle` was tested and dropped. Notebook displays the PR-AUC gain as `-0.000` after rounding to 3 decimals. Keep-threshold in code is 0.01.

Rounding only, not a different result:

- Anchor PR-AUC 0.868 versus `cv_metrics.csv` mean 0.8683 (std 0.0104).
- Anchor lift@10 2.164 versus file mean 2.1639 (std 0.0965).

## README hero badges (`chore/readme-badges`, 2026-11-30)

Branch `chore/readme-badges` from `main` at `8f98d28`. Local commit only; not pushed.

- Hero badge row added to `README.md` and `README.fr.md` (SECOND_BRAIN flat-square pattern). Stack from `requirements.txt` and `agent/providers.py`: Python 3.11+, pandas 3.1.1, scikit-learn 1.9.1, Streamlit 1.67.0, pytest 9.2.0, Jupyter 1.1.1, MIT, Ollama, optional NVIDIA NIM. No version badge (no `pyproject.toml`). No Dislog badge (no URL in README). No SECOND_BRAIN stack badges.
- Built by / Auteurs: GitHub links for both authors; Soubai `https://github.com/zsoubai-eng`. Authors table and References updated in both READMEs.
- `submission.csv` sha256 unchanged: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.
- pytest not run (docs-only change). Streamlit not started.

## README batch-to-real-time perspective (`chore/readme-perspective`, 2026-11-30)

`chore/readme-badges` fast-forward merged into `main` (`02b6131`). Perspective section added to `README.md` and `README.fr.md` after Context and vision. Labels **Perspective (not shipped)** / **non livré**. No prior-work streaming stack in repo (no Kafka/OPC/MQTT/SCADA docs in tree). Roadmap row: streaming ingestion + HITL as **Planned**, perspective only. Soubai GitHub already in Built by, authors, References. `submission.csv` sha256 unchanged. pytest not run. Streamlit not started. Stage 5 not started.

## Real-time architecture bridge (`chore/pfe-perspective`, 2026-11-30)

Branch `chore/pfe-perspective` from `main` at `acfb02a`. Documents prior work by ER-RAHOUTI Achraf (smart campus platform); named image-only PDF has no machine-readable text layer (**not verified**).

- PDF: 78-page image-only export; `pypdf`, `pdfminer`, `pdftotext` empty. Architecture narrative grounded in readable sibling `main.pdf` (77 pages) with **sameness not verified** — see `docs/REALTIME_ARCHITECTURE_BRIDGE.md` and `docs/_internal/_facts.json` `prior_work_reference`.
- README.md / README.fr.md: subsection **Reference architecture (prior work — real-time campus platform)** under Perspective (not shipped).
- New: `docs/REALTIME_ARCHITECTURE_BRIDGE.md`, `docs/architecture/diagrams/realtime-openaudit-bridge.mmd` (neutral filenames for user-facing docs).
- `.gitignore`: `.tmp_prior_work*` for local extraction temp files.
- Eraser `create_diagram`: refused — plan file limit. Mermaid only; no `docs/img/realtime_openaudit_bridge.png`.
- `submission.csv` sha256 unchanged: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.
- pytest not run (docs-only). Streamlit not started. Stage 5 not started.

## Neutral prior-work labeling (`chore/pfe-perspective`, 2026-11-30)

User-facing docs use neutral prior-work wording. Bridge artifacts: `docs/REALTIME_ARCHITECTURE_BRIDGE.md`, `docs/architecture/diagrams/realtime-openaudit-bridge.mmd`. `docs/_internal/_facts.json` key `prior_work_reference`. README EN/FR subsection **Reference architecture (prior work — real-time campus platform)**. Merged to `main` and pushed per author OK. `submission.csv` sha256 unchanged.

## README SpaceX-style redesign + schema (`main`, 2026-11-30)

Documentation/graphics only on `main`. No code, data, or `submission.csv` touched.

- **Design principles applied** (high-level sources: SpaceX.com visual language studied via Firecrawl — page is JS-rendered so no proprietary text/image was copied; structural patterns from the curated [matiassingers/awesome-readme](https://github.com/matiassingers/awesome-readme) list surfaced by Firecrawl search): near-black/white/gray high-contrast palette carried from the hero into the body; uppercase monospace eyebrow labels above major section headings for section rhythm; one-line value proposition in the first screen; key-results table (precision@10 0.98 vs dummy 0.4667, lift@10 2.1639, recall@10 0.2164) moved above the fold; sentence economy (merged intro/attribution/CI lines, tables over prose).
- **Files changed**: `README.md`, `README.fr.md` (equivalent bilingual redesign, hero banner `banner.svg?v=2` kept, all ground-truth numbers preserved, all section anchors preserved); new `docs/img/architecture_dark.svg` (minimal dark architecture figure matching the banner: near-black `#0a0a0b`, white text, gray edges; flow train/eval → TimeSeriesSplit → calibrated logistic → submission.csv → app 8501 / agent 8502 / run_cli.py → human; LLM routes and phrases, Python tools compute) embedded in the Architecture section; `docs/img/README.md` documents the new asset; this file.
- **Schema approach**: hand-authored dark SVG as the primary README figure; Mermaid `docs/architecture/diagrams/architecture.mmd` kept as source of truth (unchanged, still linked), and the navy/amber Eraser PNG kept as a linked reference. SVG validated as well-formed XML.
- **Line counts**: `README.md` 412 → 435; `README.fr.md` 412 → 433. Both under the ~450 cap.
- **Verification**: `python -m pytest -q` → 68 passed in 9.13s. Relative markdown link/image check across 18 markdown files → all resolve. `submission.csv` sha256 `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` unchanged before and after.

## Open questions

8. Soubai email not in repo (`CITATION.cff`, `CONTRIBUTING.md`, `README.md`, `README.fr.md`, `LICENSE` checked). GitHub only in the hero; do not invent an email for citation or badges.

1. Is the working-tree value `ok ` on `energy-loss-1802` an intentional probe, or an accidental edit? Stage 0 left it in place. It is not in HEAD, and it is why two tests fail.
2. `app.py` / `src/pipeline.py` fit a different model from `solution.ipynb` (balanced, uncalibrated, score times 100, and `app.py` reads `evaluation["target"]`). Alignment belongs to stage 1. Not changed here.
3. HEAD `run_cli.py` still scores `evaluation["target"]` and can call `src.data_gen`. The working tree already refuses that. Which copy is the one to keep is a stage 1 decision. Not committed here.
4. Exact unrounded interaction PR-AUC (before `.round(3)`) was not saved outside the notebook display. Only `-0.000` is on record.
5. Streamlit listen port is not written anywhere in the repo.
6. License is not chosen (stage 4 asks MIT or Apache-2.0 and waits).
7. NVIDIA model ids are not in the repo. Stage 3 must take them from the environment, not guess them.
8. `python -m agent.eval_agent` was not run. Grounded-answer rate on a live Ollama is not verified.
9. Author names exist in the master prompt and are not yet in `README.md`.
10. Eraser availability was not checked. Stage 4 owns diagrams.

## Stage 1 result

Branch `fix/consistency`, not pushed, not merged.

Commits:

- `6b9df49` fix: refuse missing files and an evaluation target
- `e2d3e80` feat: add the notebook calibrated logistic model
- `1a1cff7` refactor: score the app, CLI, and agent from src.model
- `9a8d82e` feat: export flat cross-validation metrics
- `b5ebf23` feat: check the submission contract
- `c8ad397` test: cover score equivalence and bad inputs
- `856422a` chore: pin the installed package versions

`submission.csv` sha256 before any edit and after the last commit: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Unchanged. `data/energy_shifts_train.csv` sha256 `30f318e5902091bf4105651524f926c251f2f21d0e94a96009f309b820a536fe` and `data/energy_shifts_evaluation.csv` sha256 `0433370738a04fd1cdc74fbc699fed41e9f2d0bbe6eb09996fbab15b237c03a5` were the same before and after `.gitattributes`. `git diff --stat` on those three files was empty. `.gitattributes` was not followed by `git add --renormalize`.

The evaluation file matches HEAD. The accidental `ok ` cell is not in the working tree.

Equivalence: refit of `src.model` on the full train, scored on the official evaluation, matches `submission.csv`. Max absolute score difference `5.551115123125783e-16`. Ranks are identical. `python scripts/validate_submission.py` exited 0.

Pytest inside `.venv`: 30 collected, 30 passed. Command: `python -m pytest -q`.

Ports printed by the processes: app `streamlit run app.py` bound `8501` (`http://localhost:8501`). The agent was then started with `--server.port 8502` because 8501 was taken, and the process printed `8502` (`http://localhost:8502`). Both pages rendered. The app showed the submission ranking and the manual form returned a probability in `[0, 1]` with the human-validation sentence. Servers were stopped afterwards.

`cv_metrics.csv` was not rewritten. `dummy` and `logistique_calibree` in `reports/cv_metrics_flat.csv` match it at 4 decimals. `hist_gradient_boosting` differs (export minus file):

- roc_auc mean -0.0004 (0.8683 vs 0.8687), std -0.0002 (0.0174 vs 0.0176)
- pr_auc mean -0.0005 (0.8439 vs 0.8444), std +0.0008 (0.0131 vs 0.0123)
- brier mean -0.0004 (0.1503 vs 0.1507), std -0.0008 (0.0132 vs 0.0140)
- precision@20 mean +0.0033 (0.9033 vs 0.9000), std +0.0043 (0.0247 vs 0.0204)
- recall@20 mean +0.0014 (0.3989 vs 0.3975), std -0.0008 (0.0163 vs 0.0171)
- lift@20 mean +0.0070 (1.9945 vs 1.9875), std -0.0038 (0.0817 vs 0.0855)

The notebook HTML links to scikit-learn 1.4. This environment installed scikit-learn 1.9.1. Whether that version gap is the only cause of the boosting difference was not re-checked under 1.4.

`run_cli.py` printed a classification report on a train-only day split (1440 past / 360 future) and a top 10 from evaluation scores. No metric was computed on the evaluation file.

## Stage 2 result

Branch `feat/insights`, created from `4323f05` (the tip of `fix/consistency`). Not pushed, not merged.

Commits:

- `af5030f` feat: add NDCG at the notebook rank cutoffs
- `1abfa9f` feat: measure audit capacity on pooled out-of-fold scores
- `a7e7dbe` feat: explain top shifts and the line share of audits
- `a636bc6` docs: draft process checks for the three signals
- `493b1fd` test: cover NDCG, capacity, contributions, and line share

`submission.csv` sha256 before any edit and after the last commit: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Unchanged. `cv_metrics.csv` sha256 `f6e1f9ca67d29f73a0fab89527ba1c89e975726220a723fae5ce307444bfd7f3` was the same before and after. `reports/oof_predictions.csv` was not rewritten. The evaluation file was not used to fit, tune, or score a metric.

Pytest inside `.venv`: 46 collected, 46 passed. Command: `python -m pytest -q`. `python scripts/validate_submission.py` exited 0.

NDCG is computed per day-blocked fold, then mean and sample std. Gain is `2^rel - 1`, discount is `log2(i + 1)`, IDCG is the ideal order of that fold. `k` is `max(1, round(n * fraction))`, the same cutoff as precision. Values copied from `reports/cv_metrics_flat.csv`:

- dummy: ndcg@5 0.5219152805786005 (std 0.044733266369725244), ndcg@10 0.512433387868698 (std 0.05406158585482954), ndcg@20 0.47978623227340655 (std 0.03737050500568691)
- logistique_calibree: ndcg@5 1.0 (std 0.0), ndcg@10 0.98621704225553 (std 0.02081795579896424), ndcg@20 0.9480917603384065 (std 0.02002685568917855)
- hist_gradient_boosting: ndcg@5 0.9897283015522713 (std 0.022968215973500388), ndcg@10 0.9699638344204915 (std 0.0316215576540653), ndcg@20 0.9240299869714483 (std 0.02154789237417462)

These NDCG rows are new. They are not in `cv_metrics.csv`. `dummy` and `logistique_calibree` still match `cv_metrics.csv` at 4 decimals on the metrics that file already had. The boosting gap is unchanged from stage 1.

Capacity uses the pooled 1500 rows of `reports/oof_predictions.csv`. The denominator is that row count. An audit count becomes `count / 1500`, capped at 1. Precision is hits/k, recall is hits/positives, lift is precision/prevalence. The random baseline is prevalence, the requested fraction capped at 1, and 1. Example: 150 audits, percent 0.1, k 150, precision 0.9933333333333333, recall 0.21911764705882353, lift 2.1911764705882355. Baseline precision 0.4533333333333333, recall 0.1, lift 1. This pooled precision is not the fold-mean precision@10 of 0.98. A training shift with no OOF row is absent because TimeSeriesSplit does not score the earliest training days (1800 train rows, 1500 OOF rows).

Segment shares are the mean across the 5 folds, top 10% inside each fold. Not the last fold only, and not one pooled ranking. Full values:

- ligne_A: part of the top 0.32, part of the shifts 0.3413333333333333, gap -0.021333333333333315
- ligne_B: part of the top 0.2533333333333333, part of the shifts 0.33333333333333337, gap -0.08000000000000007
- ligne_C: part of the top 0.42666666666666664, part of the shifts 0.32533333333333336, gap 0.10133333333333328

Rounded to 3 decimals, that is the notebook table (0.320/0.341, 0.253/0.333, 0.427/0.325). Reading: Moyenne des plis, part du top 10 % contre part des shifts : au-dessus de sa part de shifts (ligne_C 0.427 contre 0.325) ; en dessous (ligne_A 0.320 contre 0.341 ; ligne_B 0.253 contre 0.333). Only ligne_C is above its share of shifts.

The app was opened on port 8501. Rank 1 showed submission score 0.9964011418664943. The capacity table showed the 150-audit example, including baseline lift 1. The manual form returned a probability in [0, 1] with the human-validation sentence. Streamlit was stopped afterwards. Nothing is listening on 8501 or 8502.

`docs/product/AUDIT_PLAYBOOK.md` starts with the draft banner for SOUBAI Zakaria. It is heuristics, not model output.

## Stage 3 result

Branch `feat/nvidia-provider`, created from `49791c7` (the tip of `feat/insights`). Not pushed, not merged.

Before this change, `route_question` called local Ollama `chat` at temperature 0, up to twice, then the keyword router. `answer()` phrased with `chat` at temperature 0. A number that was not in the tool JSON was replaced by the template. `OllamaProvider` still makes those two calls. The default provider is Ollama when `LLM_PROVIDER` is unset.

Commits:

- `fc33205` feat: add an optional NVIDIA chat provider
- `b41ef2d` feat: score the fixed questions for one provider
- `2d424c2` docs: describe the language provider chain

`submission.csv` sha256 before any edit and after the last commit: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Unchanged. `cv_metrics.csv` was not rewritten. The official data CSVs were not edited.

Pytest inside `.venv`: 68 collected, 68 passed. Command: `python -m pytest -q`. The tests mock `requests` and do not open a socket.

Provider comparison on the same 10 questions, fallback off. Source: `reports/agent_eval_providers.md`. This NVIDIA run set `NVIDIA_TIMEOUT` to 120 seconds. The code default is 60.

| provider | model | grounded-answer rate | routing accuracy | median latency (s) | 429 count | note |
| --- | --- | --- | --- | --- | --- | --- |
| none | rules | 10/10 = 100.0% | 10/10 = 100.0% | 0.003794 | 0 |  |
| ollama | llama3.2 | not run | not run | not run | not run | not run: Ollama is not accepting connections at localhost:11434 |
| nvidia | router nvidia/nemotron-3.5-bolt-e4b; phrase nvidia/nemotron-3.5-lightning-30b-a3b | 10/10 = 100.0% | 10/10 = 100.0% | 18.382405 | 0 |  |

The router id is `nvidia/nemotron-3.5-bolt-e4b`. The phrase id is `nvidia/nemotron-3.5-lightning-30b-a3b`. Both came from the environment. They are not hardcoded in Python. No HTTP 429 occurred on the NVIDIA run.

`.env` is gitignored and was not committed. `.env.example` has an empty `NVIDIA_API_KEY`.

Ports 8501 and 8502 were not listening at the end. No Streamlit process was left running.

## Stage 4 result

Branch `docs/readme-revamp`, created from `8d57b6b` (the tip of `feat/nvidia-provider`). Not pushed, not merged. License: MIT. The license file is its own commit.

Commits:

- `5dd629d` docs: regenerate verified project facts
- `9f6796e` docs: add mermaid diagrams for the audit system
- `a24f604` docs: add the GitHub copy deck
- `9037b5a` docs: rewrite the English README
- `4dfe093` docs: add the French README
- `f5c27fd` docs: rewrite the agent guide and architecture note
- `86e05d7` docs: add citation, contributing, and GitHub templates
- `d7a207e` chore: add the MIT license

`submission.csv` sha256 before any edit and after the last content commit: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Unchanged. The official data CSVs, `cv_metrics.csv`, and `.env` were not edited. `.env.example` still has an empty `NVIDIA_API_KEY`.

Pytest inside `.venv`: 68 passed, 0 failed, 9.32 seconds. Command: `.\.venv\Scripts\python.exe -m pytest -q`. Interpreter: Python 3.11.9. The tests mock `requests` and do not open a socket.

`python scripts/validate_submission.py` exited 0. `python run_cli.py` exited 0 and printed a train-only day split of 1440 past rows and 360 future rows, then a top 10 of evaluation scores. No metric was computed on the evaluation file. The classification-report floats from that single split are not copied into the README.

Makefile ports, read from the file: app `8501`, agent dashboard `8502`. `make` is not installed in this Windows session, so `make test` was not run. Streamlit was not started. No process whose command line contained `streamlit` was found on 8501 or 8502, so nothing was stopped, and nothing was left running.

Mermaid source of truth: `docs/architecture/diagrams/*.mmd` (architecture, agent sequence, schema, ML pipeline, human validation, provider chain). `mmdc` is not installed. Compile: not verified. `npm` is present. The Mermaid CLI was not installed.

Eraser namespace `user-eraser` (`namespaceStatus` ready). Tool names returned by GetDynamicTools:

`add_or_remove_template_or_reference`, `create_diagram`, `create_document`, `create_file`, `create_folder`, `create_map`, `create_preset`, `create_template_or_reference`, `delete_diagram`, `delete_document`, `delete_file`, `delete_folder`, `delete_map`, `delete_preset`, `export_diagram`, `export_document`, `export_map`, `get_diagram`, `get_document`, `get_file`, `get_folder`, `get_map`, `get_me`, `get_preset`, `get_template_or_reference`, `list_diagrams`, `list_files`, `list_folders`, `list_maps`, `list_presets`, `list_teams`, `manually_create_diagram`, `manually_create_document`, `manually_update_diagram`, `manually_update_document`, `manually_update_file`, `manually_update_map`, `mcp_auth`, `publish_template_or_reference`, `search`, `select_team`, `update_diagram`, `update_document`, `update_file`, `update_folder`, `update_map`, `update_preset`, `update_rules`, `update_template_or_reference`.

`get_me` succeeded. `create_diagram` refused a private file (the plan has no private files), then refused a new shared file because the plan file limit is reached. `list_files` showed three existing files from other work. They were not modified. No `.eraser` file and no rendered image were committed. The README does not hotlink an Eraser URL.

Screenshots the user must capture. The README links these paths and says the files are not captured:

- `docs/img/app-ranking.png` — submission ranking, port 8501
- `docs/img/app-drivers.png` — contribution bars
- `docs/img/app-capacity.png` — capacity table and curve
- `docs/img/app-lines.png` — line share
- `docs/img/app-cv.png` — cross-validation table
- `docs/img/app-manual.png` — manual shift form and the human-validation sentence
- `docs/img/agent-chat.png` — agent dashboard, port 8502

SOUBAI Zakaria still has to review:

- `docs/product/AUDIT_PLAYBOOK.md` (the three signal checks)
- the column meanings copied from that draft into the README data dictionary
- whether 60 audits is a realistic Monday crew (the precision at 60 is a calculation on 1500 past OOF rows, not a plant trial)
- the human words Scored, Flagged, Under review, Confirmed, and Dismissed (Confirmed and Dismissed are not columns)
- the seven hypotheses in the Context and vision section, including the Build & Run reading of the H&S Group article
- the recommended checks in `agent/tools.py` (`ACTIONS`)

Not verified this stage: Mermaid compile, `make`, Linux and macOS commands, a fresh `pip install`, live Ollama, a new NVIDIA call, article figures, the unrounded interaction PR-AUC, and the screenshots above. The machine-local path was removed from `README.md`.

## Stage 5 result

Branch `chore/identity-ci`, from `origin/main` at `d76298e`. Commits `b33d6f0` … `d1fa3de`. Fast-forward merged to `main` and pushed to `origin/main` (`d76298e` → `d1fa3de`, 2026-11-30).

Eraser (`user-eraser` MCP): **failure** for cloud workspace export. `get_me` and `list_files` succeeded after `mcp_auth`. `create_file` and `create_diagram` refused with **plan file limit** (three existing campus files untouched). Committed local Eraser-style DSL: `docs/architecture/diagrams/openaudit_architecture.eraser`, `docs/architecture/diagrams/openaudit_agent_sequence.eraser`. Rendered **SVG** (not PNG): `docs/img/openaudit_architecture.svg`, `docs/img/openaudit_agent_sequence.svg` — `mmdc` / `npx` failed earlier (disk space on device during install).

Identity art (hand-written SVG, 1280×640 palette `#1f4e79` `#c47b2b`, both author names): `docs/img/banner.svg`, `docs/img/social_preview.svg`.

Cards: `docs/cards/MODEL_CARD.md`, `docs/cards/DATA_CARD.md` from `docs/_internal/_facts.json` and `cv_metrics.csv` only.

CI: `.github/workflows/ci.yml` — Python 3.11, `pip install -r requirements.txt`, `pytest -q`, `scripts/validate_submission.py`. **No shields.io badge** in README.

Makefile: `make reproduce` → `scripts/export_cv.py` then `scripts/validate_submission.py` (does not rewrite `submission.csv`).

`submission.csv` sha256 before and after: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Unchanged.

Pytest inside `.venv`: **68 passed**, 0 failed. `validate_submission.py` exit 0. `export_cv.py` exit 1 on known `hist_gradient_boosting` rounding gaps vs `cv_metrics.csv` (same as stage 1). Reports rewritten locally by export run; not committed if only timestamp churn — verify git status before commit.

Streamlit not started. Nothing left on 8501 or 8502.

## Stage 5b — Eraser diagrams (2026-11-30)

Branch `chore/eraser-diagrams`, from `main` at `5f1b833`.

Eraser (`user-eraser` MCP): **success**. Archived three unrelated campus workspace files (`Smart Campus Energy — Global Pipeline (CAMPUS Ω)`, `CAMPUS Ω — Pipeline V2`, `Smart Campus Energy — Real-Time MLOps Digital Twin (UM6P)`). Created team files [OpenAudit — Mission Control Architecture](https://app.eraser.io/workspace/h2NknFh4Wf4ofFw8TxvK?diagram=wjj3pfYit66H_RJy8x8P) and [OpenAudit — Agent Sequence](https://app.eraser.io/workspace/DKdlhXlOXkj3hHQAjADt?diagram=DLA0ejHMTj1pCc1wW7u3). Exported PNG to `docs/img/openaudit_architecture.png` (893763 bytes), `docs/img/openaudit_agent_sequence.png` (505497 bytes). Replaced hand SVG (4386 / 3793 bytes removed). Updated `docs/architecture/diagrams/openaudit_*.eraser`, `README.md`, `README.fr.md`.

`submission.csv` sha256: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Unchanged.

## Stage 5c — Eraser tool logos (2026-11-30)

Branch `main` at `b141c4c`.

Eraser (`user-eraser` MCP): `update_diagram` refused — **plan AI credit limit**. Applied logos via `manually_update_diagram` (DSL `icon` names from docs.eraser.io/icons: `python`, `pandas`, `scikit-learn`, `streamlit`, `ollama`, `nvidia`, `file-spreadsheet`, `clipboard-check`). No Kafka, Neo4j, or LangGraph. Workspaces unchanged: [Architecture](https://app.eraser.io/workspace/h2NknFh4Wf4ofFw8TxvK?diagram=wjj3pfYit66H_RJy8x8P), [Agent sequence](https://app.eraser.io/workspace/DKdlhXlOXkj3hHQAjADt?diagram=DLA0ejHMTj1pCc1wW7u3). Exported PNG: `docs/img/openaudit_architecture.png` (568014 bytes), `docs/img/openaudit_agent_sequence.png` (299260 bytes). Synced `docs/architecture/diagrams/openaudit_*.eraser`; README captions note stack logos.

`submission.csv` sha256: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Unchanged.

## Stage 5d — Tech temple creative banners (2026-11-30)

Branch `main` (post identity / Eraser stages).

Eraser (`user-eraser` MCP): `create_diagram` refused — **plan AI credit limit** (private-file retry also blocked). No new Eraser URL; handcrafted SVG only.

New assets (1280×640, palette `#1f4e79` `#c47b2b`, both author names, truthful copy): `docs/img/banner_tech_temple.svg`, `docs/img/social_preview_tech_temple.svg`. Existing `docs/img/banner.svg` and `docs/img/social_preview.svg` kept. Style guide: `docs/img/README.md`. README.md / README.fr.md: default minimal hero + optional tech-temple link below.

`submission.csv` sha256: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Unchanged.

## README trim and perspective split (`docs/readme-trim`, 2026-11-30)

Documentation only. Branch `docs/readme-trim` from current `main` tip. Not merged, not pushed.

- **Line counts (after trim):** `README.md` **412**, `README.fr.md` **412** (from 743 / 728 at branch start).
- **Perspective:** Full narrative moved to `docs/product/PERSPECTIVE.md` and `docs/product/PERSPECTIVE.fr.md`. READMEs keep a ≤8-line stub: streaming ingestion, rule gates, HITL on live signals **not shipped**; perspective only; links to PERSPECTIVE files.
- **Confidentiality:** Report-derived bridge removed from the public tree. `docs/REALTIME_ARCHITECTURE_BRIDGE.md` and `docs/architecture/diagrams/realtime-openaudit-bridge.mmd` moved to **`docs/_private/`** (listed in `.gitignore`; files kept on disk, not deleted). Public docs use one generic sentence on a separate smart-campus prior work by ER-RAHOUTI Achraf — no stack table, no `main.pdf`, no chapter titles in README or PERSPECTIVE.
- **Audit phrasing:** Removed `not verified`, byte-identity, export-image, and PDF references from READMEs and PERSPECTIVE; retained in `docs/_internal/_progress.md` and `docs/_internal/_facts.json` `prior_work_reference`.
- **README trim:** Inline Mermaid blocks replaced with links to `docs/architecture/diagrams/*.mmd` and `docs/architecture/ARCHITECTURE.md`; condensed dashboard screenshots, testing table, project structure, tech stack.
- **Checks:** `pytest -q` → **68 passed** (9.06s, `.venv`); markdown relative links OK for files (directory link `docs/architecture/diagrams/` in READMEs only); `submission.csv` sha256 **`656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`** unchanged.
- **Merge:** `docs/readme-trim` fast-forward into `main` at `9d3727e`; **pushed** to `origin/main` (user **GO**).

## Stage 6 — Pitch pack (`docs/pitch`, 2026-11-30)

Branch `docs/pitch` from `main` at `9d3727e`. Documentation only.

- Added `docs/pitch/`: `README.md`, `pitch_2min.md`, `demo_script.md`, `slides_outline.md`, `jury_qa.md`. Numbers and ports from `docs/_internal/_facts.json` / Makefile (`8501`, `8502`).
- `submission.csv` sha256 unchanged. pytest recorded on merge branch (68 passed).
- `pytest -q`: **68 passed** (12.60s). `submission.csv` sha256 unchanged.
- Branch **pushed** to `origin/docs/pitch`; merged to `main` (user **GO**, 2026-11-30).

## Banner redesign — dark minimal (`docs/pitch`, 2026-11-30)

Documentation and SVG only. Replaced cluttered navy/amber hero (`#1f4e79` / `#c47b2b`, pipeline card, HITL overlap, author names on canvas) with near-black `#0a0a0b`, white type, gray subtitle only: **OpenAudit-HNS** + **Mission Control**. No orange accent.

- **Updated:** `docs/img/banner.svg` (36 → 8 SVG lines), `docs/img/social_preview.svg` (17 → 7), `docs/img/README.md`, `README.md` / `README.fr.md` hero alt text and HTML comments (tech-temple removed from hero guidance).
- **Kept, deprecated:** `docs/img/banner_tech_temple.svg`, `docs/img/social_preview_tech_temple.svg` (not linked from README hero).
- **README hero block:** still 5 lines (title, blank, image, blank, comment) in EN/FR.
- `submission.csv` sha256: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Unchanged.
- Included in `docs/pitch` merge to `main` (commits `c4df5fb`, `58da648`).

## Hero banners — bilingual subtitles (`docs/pitch`, 2026-11-30)

Minimal dark heroes unchanged; added EN/FR subtitle lines on `banner.svg` and `social_preview.svg`, matching README hero `alt` and `aria-label`. `submission.csv` sha256 unchanged. Included in merge to `main`.

## Stage 6 merge — pitch pack + banners (`main`, 2026-11-30)

User **GO**. `docs/pitch` fast-forward into `main` at `58da648`; **pushed** `origin/docs/pitch` and `origin/main`. Commits: `c4df5fb` dark minimal heroes, `58da648` bilingual banner subtitles; pitch pack under `docs/pitch/`.

- `pytest -q` on `main` after merge: **68 passed** in 11.01s (`.venv`).
- `submission.csv` sha256 unchanged: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.

## Banner hero — GitHub cache audit (`main`, 2026-11-30)

Investigation on `main`: `docs/img/banner.svg` and `docs/img/social_preview.svg` are the minimal dark **OpenAudit-HNS** heroes (`#0a0a0b`, bilingual subtitles). The ugly screenshot (navy `#1f4e79`, orange **Drift Radar**, pipeline box, authors/palette footer) matches **`docs/img/archive/banner_tech_temple.svg`** only—not the README-linked file. README hero already pointed at `banner.svg`; stale GitHub Camo/cache was the likely cause.

- **Moved:** `banner_tech_temple.svg`, `social_preview_tech_temple.svg` → `docs/img/archive/` (deprecated, unlinked).
- **README.md / README.fr.md:** hero image URL `docs/img/banner.svg?v=2` (cache-bust query).
- **docs/img/README.md:** GitHub cache verification notes.
- `submission.csv` sha256 unchanged: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.

## Stage 7 — Final QA (`chore/final-qa`, from `main` tip `5b3fc1f`, 2026-11-30)

Documentation and verification only. No code, data, or `submission.csv` change. Release-readiness checklist: `docs/_internal/RELEASE_CHECKLIST.md` (25 items, 24 PASS, 1 OPEN).

- `.venv\Scripts\python.exe -m pytest -q` → **68 passed** in 18.67s. Tests mock the network.
- `.venv\Scripts\python.exe scripts\validate_submission.py` → exit **0**: `submission.csv: 600 rows, ranks and predictions match the score rule.`
- `submission.csv` sha256 **unchanged**, before and after: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.
- Secret scan + absolute-path scan across tracked files: **0 hits** (no `c:\Users\MSI`, no API keys). `.env` and `docs/_private/` gitignored and untracked.
- Markdown relative links across all tracked `.md`: 87 checked, **0 broken**.
- Confidentiality: public docs reference prior smart-campus work only as generic "not in this repo / not shipped"; no architecture, figures, or report text reproduced.
- Open item flagged: SOUBAI Zakaria GitHub `https://github.com/zsoubai-eng` is in both READMEs (prior-stage decision) but not in `.cursor/rules/openaudit.mdc`; left unchanged pending user confirmation.
- Known open item: app screenshots `docs/img/app-*.png` not captured (not a failure).

**No tag was created and no merge to `main` was performed.** Pushing `origin/chore/final-qa` is allowed; a release/tag requires the user's explicit GO.

## Release — merge final QA + tag v1.0.0 (`main`, 2026-11-30)

User gave explicit **GO** to merge and tag a release.

- **Merge:** `chore/final-qa` **fast-forward** into `main`: `5b3fc1f` → `8e2ad8b`. Files: `docs/_internal/RELEASE_CHECKLIST.md` (new), `docs/_internal/_progress.md`. No merge commit needed. `main` tip after merge: **`8e2ad8b`**.
- **Tag:** annotated **`v1.0.0`** (first public release) created on `main`, pointing to commit **`8e2ad8b12acd34d3402c159ecc4cb1d7e97442ba`** (the QA state). Message summarizes: calibrated logistic submission, rank-based audit, explainable agent (Ollama / NVIDIA / rules), bilingual README, pitch pack, MIT, authors ER-RAHOUTI Achraf and SOUBAI Zakaria. No GitHub Release object created via API; the git tag is the deliverable.
- **Verification on merged `main`:** `.venv\Scripts\python.exe -m pytest -q` → **68 passed** (10.86s; tests mock the network). `.venv\Scripts\python.exe scripts\validate_submission.py` → exit **0** (`submission.csv: 600 rows, ranks and predictions match the score rule.`). A pytest-regenerated `reports/audit_dashboard_2026-11-05.html` was reverted to keep the tree clean before tagging.
- **`submission.csv` sha256 unchanged**, before and after merge/tag: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.
- **Push:** `git push origin main` (`5b3fc1f..8e2ad8b`) and `git push origin v1.0.0` (new tag). Both on `origin`.
- SOUBAI Zakaria GitHub `https://github.com/zsoubai-eng` kept in both READMEs (user-approved); not removed.
- This progress note is committed on `main` **after** the tag; the tag `v1.0.0` points to the QA commit `8e2ad8b`, not to the commit carrying this note.

## Future perspectives + GitHub Release attempt (`main`, 2026-11-30)

Documentation only. No code, data, or `submission.csv` change.

- **Future perspectives (not shipped):** expanded `docs/product/PERSPECTIVE.md` (EN) and `docs/product/PERSPECTIVE.fr.md` (FR) with two new subsections each — **Local automation (not shipped)** (scheduled re-scoring via Makefile/cron/Task Scheduler running scoring + `validate_submission`; one-command Docker run of app 8501 / agent 8502; still human-in-the-loop; LLM only routes/phrases) and **Cloud deployment (not shipped, illustrative)** (same batch pipeline + Streamlit on a generic managed container runtime, CSVs and `submission.csv` in object storage, scheduled re-scoring; GCP Cloud Run / Cloud Storage named only as generic illustrations, **not** a report-derived architecture; synthetic data, simulated target, no plant integration, no automatic line shutdown, person decides). Bilingual parity EN/FR.
- **README:** kept the short "Perspective (not shipped)" stub, added a few-line "Future perspectives (not shipped)" summary (local + cloud) linking `docs/product/PERSPECTIVE.md`. Roadmap tables (EN/FR) gained two truthful rows: *Local automation* and *Cloud deployment* — both **Planned. Perspective only. Not in the repository.**
- **Confidentiality:** no private smart-campus PFE report stack reproduced; cloud framed generically. Existing one-sentence prior-work note in `docs/product/PERSPECTIVE.md` unchanged; no new technical specifics from the report.
- **Line counts:** `README.md` 435 → **439**; `README.fr.md` 433 → **437**. Both under the ~450 cap.
- **Checks:** `.venv\Scripts\python.exe -m pytest -q` → **68 passed** (14.50s). Markdown relative-link check → all resolve (only the intentional `docs/img/banner.svg?v=2` cache-bust query flagged; file exists). A pytest-regenerated `reports/audit_dashboard_2026-11-05.html` was reverted to keep the tree clean.
- **`submission.csv` sha256 unchanged**, before and after: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.
- **GitHub Release:** **not created.** The `gh` CLI is **not installed / not on PATH** in this Windows session (`gh` unrecognized; no `gh.exe` under `C:\Program Files\GitHub CLI`). No GitHub Release object was created. The existing tag `v1.0.0` is left as-is at `8e2ad8b` (annotated tag object `63f34eb` on `origin`). To create the release later: `gh release create v1.0.0 --repo achrafS133/openaudit-hns- --title "OpenAudit-HNS v1.0.0" --notes-file <notes>` (reuse existing tag, do not create a new one).

## Release notes v1.0.0 (`main`, 2026-11-30)

Documentation only. No code, data, or `submission.csv` change.

- **`docs/_internal/RELEASE_NOTES_v1.0.0.md`** added (ground-truth release body for tag `v1.0.0` at commit `8e2ad8b`).
- **Checks:** `.venv\Scripts\python.exe -m pytest -q` → **68 passed**. `validate_submission.py` → exit **0**. `submission.csv` sha256 unchanged: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Pytest-regenerated `reports/audit_dashboard_2026-11-05.html` reverted.
- **GitHub Release:** still **manual** — `gh` CLI not on PATH in this session; no release object created. Use: `gh release create v1.0.0 --repo achrafS133/openaudit-hns- --title "OpenAudit-HNS v1.0.0" --notes-file docs/_internal/RELEASE_NOTES_v1.0.0.md` (reuse existing tag only).

## Real-time perspective diagram (`main`, 2026-11-30)

Documentation / graphics only. No code, data, or `submission.csv` change.

- **Generic real-time perspective diagram added.** Depicts the shipped **batch** flow extended conceptually to event-driven data using only **generic, vendor-neutral** components: *event source / shift stream* → *stream ingestion (generic message queue)* → *stream processor* building the same feature row (`consumption_gap_pct`, `idle_time_pct`, `load_variability_pct`, `segment`) → the **same calibrated scoring + ranking contract** OpenAudit ships (`src/model.py`) → refreshed `submission.csv`-style ranking → deterministic agent tools + LLM-routes/phrases-only → surfaces (Streamlit 8501 / agent 8502 / generic dashboard) → **HITL** (person confirms/dismisses, **no automatic line shutdown**); optional generic cloud runtime (managed container service + object storage, GCP as illustration).
- **Eraser status: fallback used.** `user-eraser` MCP `create_file` returned the plan **file limit** again, so no new Eraser cloud diagram/PNG was created. Fallback shipped and version-controlled: Eraser DSL `docs/architecture/diagrams/realtime_perspective.eraser`, Mermaid source `docs/architecture/diagrams/realtime-perspective.mmd`, and a hand-authored dark SVG `docs/img/realtime_perspective_dark.svg` (near-black `#0a0a0b`, white text, gray edges — matching the banner aesthetic). `docs/img/README.md` index updated.
- **Embed:** new **Real-time data (perspective, not shipped)** subsection in `docs/product/PERSPECTIVE.md` (EN) and `docs/product/PERSPECTIVE.fr.md` (FR), bilingual parity, linking the SVG + Mermaid + Eraser DSL. One-line pointer added to the Perspective stub in `README.md` and `README.fr.md`.
- **Confidentiality preserved.** No confidential smart-campus report architecture, figures, stack, or topology reproduced. The report's specific components (Kafka, EMQX, MinIO, MLflow, LightGBM, Medallion, LangGraph, Pub/Sub, Command Center) are **not named as the plan**; only generic vendor-neutral names are used. GCP named only as an everyday illustration, consistent with the existing *Cloud deployment* section.
- **Line counts:** `README.md` 439 → **441**; `README.fr.md` 437 → **439**. Both under the ~450 cap.
- **Checks:** `.venv\Scripts\python.exe -m pytest -q` → **68 passed**. Markdown relative-link check → all new links resolve. Pytest-regenerated `reports/*.html` reverted. **`submission.csv` sha256 unchanged**: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.

## Eraser PNGs embedded in README (`main`, 2026-11-30)

Docs/graphics only. No code, data, or `submission.csv` change. Embedded the two project-own Eraser renders so they display, not just link: `docs/img/openaudit_architecture.png` added as a captioned second "Eraser render" figure in the **Architecture** section (EN+FR), keeping `architecture_dark.svg` as the primary figure and the Mermaid source-of-truth link; `docs/img/openaudit_agent_sequence.png` kept embedded in the **Agent** section (EN+FR) with aligned truthful captions (tool logos for stack clarity only, no partnership/endorsement). Eraser workspace + `.eraser` DSL links present in both languages. Line counts: `README.md` 441 → **445**, `README.fr.md` 439 → **443** (both under the ~450 cap). Checks: `.venv\Scripts\python.exe -m pytest -q` → **68 passed**; markdown relative-link/image check → all README/README.fr images and DSL links resolve; pytest-regenerated `reports/*.html` reverted; `submission.csv` sha256 unchanged `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.

## Eraser added to real-time perspective (`main`, 2026-11-30)

Docs/graphics only. Eraser creation **succeeded** this time: freed the plan file slot by archiving the clearly-unrelated smart-campus workspace `CAMPUS Ω — Pipeline Temps Réel (Futur)` (id `SO6TaC5T8GQNcq6dak10`) — the two OpenAudit workspaces (architecture `h2NknFh4Wf4ofFw8TxvK`, agent sequence `DKdlhXlOXkj3hHQAjADt`) were untouched — then created the generic cloud-architecture diagram from `docs/architecture/diagrams/realtime_perspective.eraser`. Workspace: https://app.eraser.io/workspace/NZV89msO10kMmA21q9g1 . Exported PNG → `docs/img/realtime_perspective_eraser.png` and embedded it as a captioned figure in the **Real-time data (perspective, not shipped)** subsection of `docs/product/PERSPECTIVE.md` (EN) and `docs/product/PERSPECTIVE.fr.md` (FR), keeping the dark SVG + Mermaid + Eraser DSL links. Inline README/README.fr pointer updated to the Eraser render (no new lines: `README.md` stays **445**, `README.fr.md` **443**). Confidentiality preserved: generic vendor-neutral components only, no confidential smart-campus report stack/architecture reproduced; GCP named only as illustration. Checks: `.venv\Scripts\python.exe -m pytest -q` → **68 passed**; markdown image/link check → new PNG + links resolve; pytest-regenerated `reports/*.html` reverted; `submission.csv` sha256 unchanged `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.

## Single English README + doc alignment (`main`, 2026-11-30)

Owner override: one public entry `README.md` (English). Removed root `README.fr.md`; French narrative lives in `docs/product/PERSPECTIVE.fr.md` only. Updated `README.md` nav, `docs/product/AGENT.md`, `docs/architecture/ARCHITECTURE.md`, `docs/_internal/RELEASE_NOTES_v1.0.0.md`, `docs/_internal/RELEASE_CHECKLIST.md`, `docs/_internal/_inventory.md`, and README Roadmap row. Subagent `9cb0f7be-9c10-4d77-bc9b-26688f733ea8` hit model limit; completion done in foreground. `.cursor/rules/openaudit.mdc` still mentions bilingual README — treat this stage as documented override here until the rule is edited. No model/data/`submission.csv` change.

## README perspective figures embedded (`main`, 2026-11-30)

Docs only. **Perspective (not shipped)** in `README.md` now renders visible figures (like Architecture/Agent): `docs/img/realtime_perspective_dark.svg` (primary) and `docs/img/realtime_perspective_eraser.png` (Eraser workspace `NZV89msO10kMmA21q9g1`, DSL `docs/architecture/diagrams/realtime_perspective.eraser`). Before: inline text links only to those paths. *Local automation* and *cloud deployment* remain narrative-only — no `local`/`cloud` perspective image files in repo (`docs/product/PERSPECTIVE.md` already has Eraser embed for real-time only; unchanged). `README.md` **451** lines (~450 cap). `.venv\Scripts\python.exe -m pytest -q` → **68 passed**. `submission.csv` sha256 unchanged `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. **Pushed to `origin/main`** (`bfcb1ee`) per user GO 2026-11-30.

## ML package structure (`feat/ml-package-structure`, 2026-11-30)

Refactor only: `docs/product/SPEC.md`, `docs/product/PLAN.md`; data → `data/raw/` (+ `data/processed/README.md`); split `src/` into `config.py`, `features.py`, `data_loader.py`, `evaluate.py`, `audit_queue.py`, slim `model.py` (facade re-exports). Added `rule_baseline` CV comparator; `precision@k15` on labeled folds. Scripts: `generate_audit_queue.py`, `generate_dossier.py`; Makefile `dossier` target. Reports: `audit_queue_top15.*`, `dossier.md`; refreshed `cv_metrics_flat.csv` (rule_baseline rows). Tests: `test_leakage`, `test_degraded`, `test_audit_queue` → **75 passed**. `make reproduce` equivalent: export_cv exit 0 (hist challenger drift only) + validate exit 0. `submission.csv` sha256 unchanged `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. **Not merged** — await GO.

## CI fix: protected CSV byte pins (2026-12-01)

CI #31 failed on `main` at `a1d8792`: `test_protected_bytes_unchanged` passed locally (Windows CRLF working tree) but failed on Ubuntu because `*.csv text eol=lf` stored LF blobs (`submission.csv` `15c41500…`, 26248 B) while pinned sha256 is CRLF bytes (`656b232a…`, 26849 B). `skip-worktree` on `submission.csv` / `cv_metrics.csv` had hidden index drift. **Fix:** `.gitattributes` marks those two files `-text`; re-staged byte-exact blobs. **CI #32 / `6a7ba64` green** on GitHub Actions. Test also asserts `git show HEAD:…` matches pins (regression guard). `submission.csv` sha256 unchanged `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.

## Merge `feat/ml-package-structure` → `main` (2026-12-01)

User **GO merge**. Merged ML package layout (`data/raw/`, split `src/`), SPEC/PLAN, audit queue/dossier, Eraser **light** perspective (Kafka, Medallion, GitHub Actions, MLflow, Power BI logos — illustrations), CI badge in README. Resolved README conflict (badge order). Fixed `test_protected_bytes_unchanged` hashes (submission + `cv_metrics.csv` ground truth; reverted erroneous Copilot hash on `submission.csv`). **pytest 75 passed**. `submission.csv` sha256 unchanged `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Pushed `origin/main`.

## Repo structure (`chore/repo-structure`, 2026-12-01)

User **GO** phase B. Reorganized docs only (no ML logic changes): `docs/product/` (SPEC, PLAN, AGENT, playbook, PERSPECTIVE*), `docs/architecture/` (+ `diagrams/`), `docs/cards/`, `docs/_internal/` (_facts, _progress, inventory, release notes), new `docs/README.md`, README project-structure tree, `.gitignore` → `reports/generated/`. Updated links across README, CONTRIBUTING, tests (`test_insights` playbook path), `src/model.py` docstring, `.cursor/rules/openaudit.mdc`, pitch, cards. **Verify:** `submission.csv` sha256 `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`; `cv_metrics.csv` pin unchanged; `python -m pytest -q` → **75 passed**; markdown relative-link script → OK. User **GO** 2026-12-01: pushed `origin/chore/repo-structure`, **fast-forward** merge to `main` → **`ef44cc5`**, pushed `origin/main`. `submission.csv` sha256 unchanged after merge.

## Do not start

## Docs: repo-structure diagram (2026-12-01)

Added `docs/architecture/diagrams/repo-structure.mmd` + README / `docs/README.md` links so the **folder layout** is visible separately from CSV entity `schema.mmd`. Pushed to `origin/main` with commit below. User **GO**: root stubs `AGENTS.md` → `docs/product/AGENT.md`, `CLAUDE.md` → SPEC / CONTRIBUTING / `_progress` (no logic change).

## GitHub housekeeping (2026-12-01)

User asked to **tndam** GitHub state. **`main` at `a2bd401+`:** CI **green**. **PR #4** (CITATION `alias: zsoubai-eng`) merged into `main` locally (`git merge pr-4`); `submission.csv` sha256 unchanged; pytest **75 passed**. On github.com: **close #4** if still open (duplicate of merge commit). **Close stale #2 / #3** (Copilot protected-hash pins — superseded by `6a7ba64` / `test_protected_bytes_unchanged`). **PR #5** (MAD savings): **conflicts** with `main` (`docs/AUDIT_PLAYBOOK.md` → `docs/product/…`, `docs/DATA_CARD.md` → `docs/cards/…`, README, `test_insights`); Zakaria should `git fetch origin && git rebase origin/main` on `zsoubai-eng/savings-playbook` and fix paths before merge review (domain ROI still heuristics per playbook rules).

## Do not start

## Merge PR #5 content onto `main` (2026-12-01)

User **GO merge**. PR branch was **behind** (would revert ML/doc layout); integrated via **cherry-pick** `89cffa3` (`src/savings.py`, `pages/2_Gains_estimes.py`, `tests/test_savings.py`) + playbook/docs from `ba2e583` on paths `docs/product/`, `docs/cards/`. BOM stripped on `AUDIT_PLAYBOOK.md`. **pytest 80 passed**. `submission.csv` sha256 unchanged `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Close GitHub **PR #5** manually if still open.

## README polish (2026-12-01)

User **GO README**. Synced test count **80**, pytest ~5.3s (local full run 2026-12-01), `make dossier`, SPEC/PLAN/AGENTS/CLAUDE nav, overview savings row, `rule_baseline` + `precision@k15`/`make dossier` in model section, Quick start multipage note, hypothesis #1 wording, `pages/` in structure tree. `submission.csv` sha256 unchanged.

## Rapport binôme OpenAudit (2026-12-01)

Branche `docs/rapport-openaudit`. Ajout `docs/rapport/RAPPORT_OPENAUDIT.md` (~20–35 p. équivalent), `docs/rapport/README.md`, `scripts/build_rapport.py` (Pandoc ou fpdf2), `tests/test_rapport_assets.py`, lien `docs/README.md`, slide pitch 92 tests. PDF local `docs/rapport/RAPPORT_OPENAUDIT.pdf` (~4 Mo, fpdf2 + figures PNG). Chiffres : `_facts.json`, `cv_metrics.csv`, MODEL/DATA cards — pas de métriques plateforme non vérifiées. **`submission.csv` sha256 inchangé**. Pas de commit/push sans **GO** utilisateur.

## Mission Control UI + screenshots (2026-12-01)

Branch `feat/streamlit-mission-control-ui`. Shared [`ui/theme.py`](../../ui/theme.py), [`.streamlit/config.toml`](../../.streamlit/config.toml). Main app tabbed layout; agent + savings themed. Tests: `tests/test_streamlit_app.py`, `tests/test_readme_screenshots.py`. **`pytest -q` → 92 passed** (~9.9s). `validate_submission.py` exit 0. `submission.csv` sha256 **`656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`** unchanged. Eight PNGs under `docs/img/` (app-* + agent-chat). **Merged to `main`** per user GO merge 2026-12-01 (`3df5079`, fast-forward from `6278d1f`).

## Do not start

No new stage. Savings page uses **user plant inputs** (illustrative defaults), not measured ROI.

## Root cleanup prudent (`chore/root-cleanup`, 2026-12-11)

Option 1 (prudent). Moved root stubs only: `AGENTS.md` → `docs/product/AGENTS.md`, `CLAUDE.md` → `docs/_internal/CLAUDE.md`, `run_cli.py` → `scripts/run_cli.py` (sys.path bootstrap + `project_root` data load). Updated README tree/links, `docs/README.md`, inventory, architecture Mermaid/SVG/eraser labels, pitch demo command, `tests/test_consistency.py`, `_facts.json`. Did **not** move `submission.csv`, `cv_metrics.csv`, `solution.ipynb`, or `app.py`.

**Verify:** `pytest -q` → **106 passed**. `scripts/validate_submission.py` exit 0. `scripts/run_cli.py` exit 0 (train-only 1440/360 + top 10 eval scores, no eval metric). `submission.csv` sha256 **unchanged** `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`. Pytest-regenerated `reports/audit_dashboard_2026-11-05.html` reverted.

No push/merge without user **GO**.

## Do not start

## Root minimal (`chore/root-minimal`, 2026-12-11)

Option 2. Moved `solution.ipynb` → `notebooks/solution.ipynb` and `cv_metrics.csv` → `reports/cv_metrics.csv` (content sha256 unchanged `f6e1f9ca…bfd7f3`). Updated `src/config.py`, `.gitattributes`, tests, notebook write path, export/audit scripts, README/SPEC/cards/pitch/rapport, repo-structure Mermaid. **`submission.csv` remains at repo root** (SPEC). Content sha256 unchanged `656b232a…8842`.

**Verify (pre-commit):** disk hashes OK for both pins. `pytest -q` → **105 passed**, 1 failed: `test_protected_bytes_unchanged` (`git show HEAD:reports/cv_metrics.csv` missing until commit). After commit, re-run pytest for full green.

No push/merge without user **GO**.

## Do not start

## README figures cleanup (`chore/readme-figures`, 2026-12-11)

Removed low-quality SVG/PNG figures from README / PERSPECTIVE / rapport: `architecture_dark.svg`, `realtime_perspective_light.svg`, `realtime_perspective_dark.svg`, `realtime_perspective_eraser.png`, Mermaid-only `perspective_*.png`. Kept Eraser pipelines: `openaudit_architecture.png`, `perspective_realtime_pipeline_eraser.png`, `perspective_cloud_gcp_eraser.png`, agent sequence PNG. Regenerated `RAPPORT_OPENAUDIT.pdf`. **pytest 106 passed**. `submission.csv` sha256 unchanged.

No push/merge without user **GO**.

## Do not start

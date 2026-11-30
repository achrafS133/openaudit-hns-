# Progress

Repo: `achrafS133/openaudit-hns-`. One commit on `main`: `748b9d7` (2026-11-28).

Stage 0 did not create a branch, did not commit, and did not change model code or `submission.csv`.

## Checklist

- [x] Stage 0 — Recon (read only). Facts, inventory, this file. 2026-11-30.
- [ ] Stage 1 — Consistency and reproducibility. Branch `fix/consistency`.
- [ ] Stage 2 — Insights and creative features. Branch `feat/insights`.
- [ ] Stage 3 — NVIDIA provider. Branch `feat/nvidia-provider`.
- [ ] Stage 4 — README, diagrams, bilingual docs, governance. Branch `docs/readme-revamp`. License choice still open.
- [ ] Stage 5 — Identity, cards, CI. Branch `chore/identity-ci`.
- [ ] Stage 6 — Pitch pack. Branch `docs/pitch`.
- [ ] Stage 7 — Final QA. Branch `chore/final-qa`. Do not push or tag.

## Stage 0 result

- `docs/_facts.json` written from the files on disk and from `cv_metrics.csv`.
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

## Open questions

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

## Do not start

Stage 1 waits for an explicit go. Do not merge or push.

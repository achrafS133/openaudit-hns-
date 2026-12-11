# Slides outline (~12–15 slides)

Build the deck in your tool of choice. Use repo assets: `docs/img/banner.svg`, `openaudit_architecture.png`, `openaudit_agent_sequence.png`. Do not paste confidential prior-report figures.

| # | Title | Content (bullets) |
| --- | --- | --- |
| 1 | OpenAudit-HNS | Subtitle: Mission Control — energy drift ranking. Authors + roles. MIT repo link. |
| 2 | Constraint | Cannot audit every shift. 1800 train / 600 eval shifts (synthetic). Human decides. |
| 3 | Deliverable | `submission.csv`: score, rank, prediction @ 0.5. Validator + fixed sha256. |
| 4 | Model choice | Calibrated logistic vs dummy vs boosting. Retention rule: PR-AUC within 0.01. |
| 5 | Rank quality | Table: precision@10 / lift@10 — dummy vs `logistique_calibree` from `reports/cv_metrics.csv`. Footnote: @10 = top 10% of fold. |
| 6 | Time respect | Day-blocked `TimeSeriesSplit`, 5 folds. No eval metrics. Calibration 3 inner folds. |
| 7 | Architecture | Figure: `docs/img/openaudit_architecture.png`. Train → score → rank → surfaces → human. |
| 8 | App 8501 | Ranked list, capacity curve (OOF), contributions, CV table — read-only submission. |
| 9 | Agent 8502 | Sequence PNG. Tools compute; LLM routes/phrases. Provider fallback chain. |
| 10 | Monday audit | Two lenses: fold precision@10 vs 60-audit OOF budget (`src/capacity.py`). Soubai validates crew hypothesis. |
| 11 | HITL & playbook | State diagram ref: `human-validation.mmd`. Playbook = draft heuristics, not coefficients. |
| 12 | What we refused | No SMOTE, no threshold search, no line shutdown, no eval leakage. |
| 13 | Perspective (not shipped) | Link `docs/product/PERSPECTIVE.md`. Streaming/HITL = future, not in repo. |
| 14 | Quality | 92 pytest, Mission Control screenshots, CI workflow, README, MODEL/DATA cards, `docs/rapport/`. |
| 15 | Close | “Where ML meets the shop floor.” QR or URL to GitHub. Call to validate playbook with process. |

## Speaker notes reminders

- Say **simulated target** once per deck.
- Distinguish **fold @10%** from **60 audits** explicitly.
- Never claim shop-floor deployment or real Dislog meters without evidence in repo.
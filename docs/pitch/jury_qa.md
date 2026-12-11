# Jury Q&A (grounded answers)

Sources: `docs/_internal/_facts.json`, `README.md`, `notebooks/solution.ipynb`, `tests/`. If a fact is not in those files, the answer says so.

## Data & leakage

**Q: Is this real plant data?**  
No. The notebook describes fictive data and a simulated target. Metrics are day-blocked CV on training history, not a field trial.

**Q: Did you use the evaluation set to train or tune?**  
No. The evaluation CSV has no `target` column. The retained model is fit on the full training file only to produce scores; selection used `reports/cv_metrics.csv` from training folds only.

**Q: Why 0.5 for `prediction`?**  
Submission contract: `yes` iff `score >= 0.5`. No threshold search (notebook choice).

## Model

**Q: Why logistic regression instead of boosting?**  
Mean PR-AUC within **0.01** of the best challenger; retained name `logistique_calibree`. Dummy precision@10 **0.4667** vs calibrated **0.98** (fold means in `reports/cv_metrics.csv`).

**Q: Interaction features?**  
`gap_x_idle` was tested and dropped (displayed gain **-0.000** at 3 decimals; keep rule requires ≥ 0.01 mean PR-AUC gain).

**Q: SMOTE / class weights?**  
Not used (notebook: target not treated as rare on this history).

## Ranking & capacity

**Q: What does precision@10 mean?**  
Top **10%** of each test fold (`k = max(1, round(n * 0.10))`), not “10 rows”.

**Q: Monday — 60 audits?**  
`src/capacity.py` on 1500 OOF rows: at 60 audits, precision **1.0**, recall **0.0882…**, lift **2.206…** (past OOF label in facts). Whether 60 is a realistic crew size is for SOUBAI Zakaria to validate.

## Agent & LLM

**Q: Can the LLM change the score or rank?**  
No. Tools compute in Python from `submission.csv` and frozen coefficients. The LLM picks a tool and phrases JSON. Tests reject ungrounded numbers.

**Q: What if Ollama or NVIDIA is down?**  
Fallback chain: NVIDIA → Ollama → **rules mode** (`LLM_PROVIDER=none` skips models). Provider comparison: `reports/agent_eval_providers.md` (NVIDIA and rules runs recorded; Ollama not run in that file).

**Q: Is raw CSV sent to the cloud?**  
NVIDIA client refuses payloads that look like raw CSV headers.

## Human-in-the-loop

**Q: Does the model stop a production line?**  
No. Stated in the notebook and README. Human path states (Confirmed / Dismissed) are not stored columns — workflow language for SOUBAI Zakaria to validate.

**Q: Playbook — are those model features?**  
No. `docs/product/AUDIT_PLAYBOOK.md` drafts checks on the three signals; heuristics to validate with SOUBAI Zakaria.

## Engineering

**Q: Reproducibility?**  
`requirements.txt` pinned; `scripts/validate_submission.py`; `make reproduce` exports CV flat file and re-validates submission without rewriting it. CI: pytest + validator on `main`.

**Q: submission.csv integrity?**  
Sha256 `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` (26849 bytes). Validator checks ranks, scores in `[0,1]`, and 0.5 rule.

## Scope & roadmap

**Q: Real-time Kafka / digital twin in the repo?**  
Not shipped. Batch pipeline only. Forward view: [docs/product/PERSPECTIVE.md](../product/PERSPECTIVE.md).

**Q: Separate smart-campus prior work?**  
ER-RAHOUTI Achraf’s academic prior project is **not part of this repository**; no report architecture reproduced in public docs.

## Authors

**Q: Who owns what?**  
ER-RAHOUTI Achraf: pipeline, model, agent, app, tests. SOUBAI Zakaria: process framing, drift definition, audit priorities, HITL validation. Links: README authors table.
# OpenAudit-HNS v1.0.0

**Calibrated scoring · Rank-based audit · Explainable agent · Human-in-the-loop** — Dislog / DMD Mission Control for detecting energy drifts. Synthetic shift data; the target is simulated.

Repository: [achrafS133/openaudit-hns-](https://github.com/achrafS133/openaudit-hns-) · Tag: `v1.0.0` (commit `8e2ad8b`)

---

## Highlights

- **Deliverable:** `submission.csv` — 600 evaluation shifts with `sample_id`, calibrated `score` ∈ [0, 1], `rank` 1–600, and `prediction` (`yes` iff score ≥ 0.5; no threshold search).
- **Model:** Retained **calibrated logistic regression** (`CalibratedClassifierCV`, sigmoid, 3 inner folds). Compared with a prior dummy and a HistGradientBoosting challenger; logistic kept when mean PR-AUC stays within 0.01 of the best model.
- **Cross-validation:** **TimeSeriesSplit** on calendar days, **5 folds** — a day is never split across train and test. Metrics come from `reports/cv_metrics.csv` only; the evaluation file is not used for fit, tuning, or metrics.
- **Key results (logistic vs dummy, top 10% of each test window — `@10` is 10% of the fold, not 10 rows):**

  | Model | precision@10 | recall@10 | lift@10 |
  | --- | --- | --- | --- |
  | Calibrated logistic | **0.98** (std 0.0298) | 0.2164 (std 0.0097) | **2.1639** (std 0.0965) |
  | Prior dummy | 0.4667 (std 0.0471) | 0.1031 (std 0.0119) | 1.0313 (std 0.1195) |

- **Ranking quality:** NDCG at 5%, 10%, and 20% cutoffs (`reports/cv_metrics_flat.csv`). **Capacity curve** and **line share** views via `src/capacity.py` on pooled OOF scores (1500 rows).
- **Agent:** Eight Python tools (`top_k`, `explain_row`, `segment_summary`, `compare_segments`, `compare_days`, `daily_audit_plan`, `audit_dashboard`, `audit_devis_pdf`). **LLM routes and phrases only;** tools compute numbers; ungrounded figures are dropped. Default **Ollama** (`LLM_PROVIDER` unset); optional **NVIDIA**; **rules fallback** if providers fail.
- **Documentation:** English **README**, dark minimal hero (`docs/img/banner.svg`), primary architecture figure (`docs/img/openaudit_architecture.png`), Eraser renders, six Mermaid diagrams under `docs/architecture/diagrams/`. French perspective notes: `docs/product/PERSPECTIVE.fr.md`.
- **Pitch pack:** `docs/pitch/` (2-minute pitch, slides outline, demo script, jury Q&A).
- **Cards:** `docs/cards/MODEL_CARD.md`, `docs/cards/DATA_CARD.md` — grounded in `reports/cv_metrics.csv` and `docs/_internal/_facts.json`.
- **License:** MIT (both authors). **CI:** GitHub Actions — `pytest` + `scripts/validate_submission.py` on push/PR to `main`.

---

## Quality and verification

| Check | Result |
| --- | --- |
| pytest | **68 passed** (network mocked; no live Ollama/NVIDIA in tests) |
| `validate_submission.py` | exit **0** — 600 rows; ranks and predictions match the score rule |
| `submission.csv` sha256 | `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` |

Ground-truth index: `docs/_internal/_facts.json` (regenerated 2026-11-30). Release checklist: `docs/_internal/RELEASE_CHECKLIST.md`.

---

## Scope and ethics

- The **score does not stop a line** — a **person decides** what to audit.
- The **evaluation file has no target** and was **never** used for fitting, tuning, or reported metrics.
- `docs/product/AUDIT_PLAYBOOK.md`, Monday crew-size examples, and column meanings are **heuristics to validate with SOUBAI Zakaria** — not model output.

---

## Perspective (not shipped)

Forward-looking local automation and illustrative cloud deployment (e.g. GCP) are described in [docs/product/PERSPECTIVE.md](../product/PERSPECTIVE.md) ([fr](../product/PERSPECTIVE.fr.md)). No confidential prior-report architecture is reproduced in public docs.

---

## Authors

| Name | Role | Links |
| --- | --- | --- |
| **ER-RAHOUTI Achraf** | AI / Data Engineer | [LinkedIn](https://www.linkedin.com/in/achraf-errahouti/) · [GitHub](https://github.com/achrafS133) |
| **SOUBAI Zakaria** | Process Engineer \| Industrial Engineering | [LinkedIn](https://www.linkedin.com/in/soubai-zakaria/) |

*Built by a data/AI engineer and a process engineer: where ML meets the shop floor.*

---

## Known open items

- **App and agent screenshots** (`docs/img/app-*.png`) were not captured in the final QA pass.
# Implementation checklist — ML package structure

Branch: `feat/ml-package-structure`. Do not push without **GO**.

## Phase 0 — Spec

- [x] `docs/product/SPEC.md`
- [x] `docs/product/PLAN.md` (this file)
- [ ] One-line pointers in `docs/_internal/_inventory.md`

## Phase 1 — Data paths

- [ ] `data/raw/energy_shifts_{train,evaluation}.csv` (git mv)
- [ ] `data/processed/README.md`
- [ ] `src/config.py` path constants + `SUBMISSION_SHA256`
- [ ] `src/data_loader.py` with raw-first + legacy flat `data/*.csv` fallback warning

## Phase 2 — `src/` modules

- [ ] `src/features.py` — ColumnTransformer preprocessor
- [ ] `src/evaluate.py` — CV metrics, `metrics_at_k(..., k=15)`
- [ ] `src/model.py` — estimators + `rule_baseline` + predict/rank
- [ ] `src/audit_queue.py` — Top-15 + drivers
- [ ] `src/model.py` re-exports for backward compatibility

## Phase 3 — Scripts

- [ ] Update `scripts/export_cv.py`, `scripts/validate_submission.py`
- [ ] `scripts/generate_audit_queue.py` → `reports/audit_queue_top15.{csv,json}`
- [ ] `scripts/generate_dossier.py` → `reports/dossier.md`
- [ ] Optional Makefile target `dossier`

## Phase 4 — Tests

- [ ] `tests/test_leakage.py`
- [ ] `tests/test_degraded.py`
- [ ] `tests/test_audit_queue.py`
- [ ] `tests/test_consistency.py` paths updated; refit == `submission.csv`

## Phase 5 — Docs and verify

- [ ] `README.md`, `DATA_CARD.md`, `CONTRIBUTING.md`, `_inventory.md` paths → `data/raw/`
- [ ] `docs/_internal/_facts.json` file paths if needed
- [ ] `docs/_internal/_progress.md` entry + command outputs below

## Acceptance

| Check | Expected |
|-------|----------|
| `pytest -q` | All passed (baseline 68+) |
| `make reproduce` | exit 0 |
| `submission.csv` sha256 | `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` |

## Command log (fill after run)

```text
pytest -q:
75 passed in 8.40s

export_cv.py + validate_submission.py:
exit 0 (hist_gradient_boosting drift logged; blocking models match cv_metrics.csv)

submission.csv sha256:
656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842
```

## Deferred (explicit)

- OOF threshold sweep → `reports/threshold_sweep_oof.csv` (optional; does not change submission)
- Remove legacy `data/*.csv` fallback after one release
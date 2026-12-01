# Data card — OpenAudit-HNS

Facts are taken from [docs/_internal/_facts.json](../_internal/_facts.json) (`generated`: 2026-11-30). This card does not invent columns or counts.

## Challenge context

| Field | Value |
| --- | --- |
| Challenge | Dislog / DMD, Mission Control — detecting energy drifts |
| Data nature | Synthetic shift files; simulated `target` on the training file only |
| Deliverable | `submission.csv`: `sample_id`, `score`, `rank`, `prediction` |

## Training file (`data/raw/energy_shifts_train.csv`)

| Attribute | Value |
| --- | --- |
| SHA-256 | `30f318e5902091bf4105651524f926c251f2f21d0e94a96009f309b820a536fe` |
| Rows | 1800 |
| Columns | `sample_id`, `observation_date`, `segment`, `consumption_gap_pct`, `idle_time_pct`, `load_variability_pct`, `target`, `split` |
| `target` | 811 `yes`, 989 `no` (share 811/1800 ≈ 45.1% at one decimal) |
| Dates | 2026-09-01 … 2026-10-30 (60 days) |
| Segments | ligne_A 609, ligne_B 598, ligne_C 593 |
| Missing cells | 0 |
| `sample_id` | Unique |

**Column meanings (draft)** — from [AUDIT_PLAYBOOK.md](../product/AUDIT_PLAYBOOK.md), to validate with SOUBAI Zakaria; not model output.

| Column | Meaning |
| --- | --- |
| `consumption_gap_pct` | Shift consumption vs line reference, percent |
| `idle_time_pct` | Idle or standby share of the shift, percent |
| `load_variability_pct` | Load variation during the shift, percent |
| `target` | `yes` = simulated overconsumption on the next shift (notebook wording) |

## Evaluation file (`data/raw/energy_shifts_evaluation.csv`)

| Attribute | Value |
| --- | --- |
| SHA-256 | `0433370738a04fd1cdc74fbc699fed41e9f2d0bbe6eb09996fbab15b237c03a5` |
| Rows | 600 |
| Columns | Same as train **without** `target` |
| Dates | 2026-10-31 … 2026-11-19 (20 days) |
| Segments | ligne_A 204, ligne_B 206, ligne_C 190 |
| Missing cells | 0 |
| `sample_id` | Unique |
| Overlap with train ids | 0 |

## Rules enforced in this repository

- The evaluation file has **no target**. It is not used for fitting, tuning, or metrics.
- `submission.csv` must list exactly the evaluation `sample_id` values, 600 rows, scores in `[0, 1]`, ranks `1..600` by descending score (then `sample_id`), `prediction` is `yes` iff `score >= 0.5`.

## Submission file (`submission.csv`)

| Attribute | Value |
| --- | --- |
| SHA-256 | `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` |
| Bytes | 26849 |
| Rows | 600 |
| Score range (raw) | 0.0018412489934901044 … 0.9964011418664943 |
| `prediction` | 283 `yes`, 317 `no` |

## Authors

- **ER-RAHOUTI Achraf** — data pipeline, files on disk  
- **SOUBAI Zakaria** — process framing and validation of audit logic (heuristics, not model output)
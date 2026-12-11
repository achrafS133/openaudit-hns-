# OpenAudit-HNS — evaluation dossier

Synthetic data; simulated target. A person decides; the score does not stop a line.

**submission.csv** sha256: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`

## Metrics source

- `reports/cv_metrics.csv` — day-blocked CV (train only)
- `reports/cv_metrics_flat.csv` — flat summary
- `reports/oof_predictions.csv` — pooled OOF scores (train only)

The 600-row evaluation file has **no target** and is not used for labeled metrics.

### Retained model (CV means)

| metric | mean | std |
| --- | --- | --- |
| pr_auc | 0.8682625427648454 | 0.010379805742613445 |
| precision@10 | 0.9800000000000001 | 0.0298142396999972 |
| recall@10 | 0.21638735546191387 | 0.009653540699393021 |
| lift@10 | 2.1638735546191388 | 0.0965354069939302 |

## Top-15 audit queue

Line share (informational): `{'ligne_B': 7, 'ligne_C': 7, 'ligne_A': 1}`

- rank 1: `energy-loss-2247` score=0.9964011418664943
- rank 2: `energy-loss-2229` score=0.994108732070381
- rank 3: `energy-loss-2394` score=0.9917313190579015
- rank 4: `energy-loss-1820` score=0.9894142935834547
- rank 5: `energy-loss-2189` score=0.9887240151398656

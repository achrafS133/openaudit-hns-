# Processed data (local only)

Optional outputs from validation or fold splitting may land here. They must **not** incorporate evaluation labels into train statistics.

This directory is empty in git by default. Examples (not shipped):

- Schema-validated copies of raw CSVs after checks
- Per-fold train indices for reproducibility experiments

Official scoring still reads `data/raw/` and writes ranks to root `submission.csv`.
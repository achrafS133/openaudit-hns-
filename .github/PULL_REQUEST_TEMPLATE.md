## Summary

## Test plan

- [ ] `python -m pytest -q` (no network)
- [ ] `python scripts/validate_submission.py` if the scoring path changed
- [ ] `submission.csv` sha256 unchanged unless this change is allowed to rewrite it
- [ ] No API key and no absolute machine path in the diff

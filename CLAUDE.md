# Notes for coding agents (Claude, Cursor, …)

Project: **OpenAudit-HNS** — Dislog / DMD Mission Control, energy drift ranking. Synthetic data, simulated target.

## Read first

| Doc | Why |
| --- | --- |
| [README.md](README.md) | Quick start, ports **8501** (app) / **8502** (agent) |
| [docs/product/SPEC.md](docs/product/SPEC.md) | Metrics rules, leakage, protected pins |
| [docs/product/PLAN.md](docs/product/PLAN.md) | Implementation checklist |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Ground rules, owners, checks |
| [docs/_internal/_progress.md](docs/_internal/_progress.md) | Stage log — update when a stage ends, then STOP |

Cursor workspace rules: `.cursor/rules/openaudit.mdc` (if present locally).

## Hard constraints

1. Do **not** change `submission.csv` or refit on `data/raw/energy_shifts_evaluation.csv` unless the user gives an explicit GO and you record sha256 before/after.
2. Pinned `submission.csv` sha256: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.
3. The LLM never computes metrics, scores, or ranks.
4. Tests must not use the network; mock HTTP.

## Verify before you finish

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\validate_submission.py
```

## Doc map

[Index of all docs](docs/README.md) · [repo layout Mermaid](docs/architecture/diagrams/repo-structure.mmd).
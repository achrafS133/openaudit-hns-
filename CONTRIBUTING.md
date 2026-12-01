# Contributing

OpenAudit-HNS is the Dislog / DMD Mission Control prototype for detecting energy drifts. The data files are synthetic. The target is simulated.

## Owners

| Person | Owns |
| --- | --- |
| [ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/) | data pipeline, scoring model, LLM agent, Streamlit app, tests |
| [SOUBAI Zakaria](https://www.linkedin.com/in/soubai-zakaria/) | process and domain framing, the definition of energy drifts and audit priorities, operational use cases, validation of the audit logic and the human-in-the-loop workflow |

GitHub code ownership in `.github/CODEOWNERS` is `@achrafS133` only.

## Ground rules

- `submission.csv` is the deliverable. Do not edit it unless a stage says so. Its sha256 at the stage 4 fact file is `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.
- Do not fit, tune, or score a metric on `data/raw/energy_shifts_evaluation.csv`. That file has no `target` column.
- The language model routes and phrases. Python computes scores, ranks, and metrics.
- Domain wording in `docs/product/AUDIT_PLAYBOOK.md` is validated by SOUBAI Zakaria. It is not a model result.
- Do not commit `.env`, API keys, or absolute machine paths. `.env.example` keeps `NVIDIA_API_KEY` empty.
- Tests must not call the network. Mock HTTP.

## Checks

From the repository root, with the project virtual environment:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\validate_submission.py
```

Stage 4 ran both. Pytest: 68 passed, 0 failed, Python 3.11.9. The validator exited 0.

## Commits

Use Conventional Commits (`feat`, `fix`, `docs`, `refactor`, `test`, `chore`). One branch per stage. Do not force-push. Do not push or merge without an explicit go-ahead.

License: [MIT](LICENSE). Copyright 2026 ER-RAHOUTI Achraf and SOUBAI Zakaria.

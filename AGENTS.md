# Agent entry points (root stub)

Full operator guide: **[docs/product/AGENT.md](docs/product/AGENT.md)**. System diagrams: [docs/architecture/ARCHITECTURE.md](docs/architecture/ARCHITECTURE.md).

## Commands (from repo root)

| Command | Role |
| --- | --- |
| `make agent` or `streamlit run agent/dashboard.py` (port **8502**) | Chat UI |
| `python -m agent.cli` | Interactive CLI |
| `python -m agent.explain` | Export `agent/logistic_params.json` from train only |
| `python -m agent.eval_agent` | Fixed eval questions (needs provider; optional) |

The LLM **routes and phrases only**. Scores and ranks come from `submission.csv` and deterministic tools in `agent/`.

## Layout

| Path | Role |
| --- | --- |
| `agent/tools.py`, `agent/explain.py` | Tool implementations |
| `agent/providers.py` | Ollama / NVIDIA / rules fallback |
| `agent/dashboard.py` | Streamlit on 8502 |

Tests: `tests/test_agent.py`, `tests/test_providers.py` (no network).

## Authors

ER-RAHOUTI Achraf — agent implementation. SOUBAI Zakaria — audit vocabulary and playbook validation ([docs/product/AUDIT_PLAYBOOK.md](docs/product/AUDIT_PLAYBOOK.md), heuristics, not model output).
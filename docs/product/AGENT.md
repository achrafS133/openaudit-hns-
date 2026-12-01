# OpenAudit agent

The language model routes and phrases. Python computes every number from `submission.csv`. The score does not stop a line. The shift files are synthetic and the target is simulated.

English project page: [README.md](../../README.md#agent). Diagrams: [docs/architecture/ARCHITECTURE.md](../architecture/ARCHITECTURE.md). Provider chain source: [docs/architecture/diagrams/provider-chain.mmd](../architecture/diagrams/provider-chain.mmd). Sequence source: [docs/architecture/diagrams/agent-sequence.mmd](../architecture/diagrams/agent-sequence.mmd).

## Run

Ollama is optional. Without it, the agent answers with template sentences and shows `[mode règles: Ollama indisponible]` plus `[provider: rules]`.

Windows, ports pinned in the Makefile:

```powershell
.\.venv\Scripts\python.exe -m streamlit run agent/dashboard.py --server.port 8502 --server.headless true
.\.venv\Scripts\python.exe -m agent.cli
.\.venv\Scripts\python.exe -m agent.explain
```

`python -m agent.cli` waits for a line. An empty line or `quit` stops it. Stage 4 did not run it.

`python -m agent.explain` rewrites `agent/logistic_params.json` from the training CSV. Stage 4 did not run it, so that file was not rewritten.

Linux and macOS were not run on this machine. Use `.venv/bin/python` and the same `--server.port 8502`. That path is **not verified** here. The Makefile points `PY` at `.venv/Scripts/python`.

## Tools

`top_k`, `explain_row`, `segment_summary`, `compare_segments`, `compare_days`, `daily_audit_plan`, `audit_dashboard`, `audit_devis_pdf`.

Scores and ranks shown to the user are the values in `submission.csv`. Contributions use the frozen coefficients. A number that is not in the tool JSON is dropped and the template sentence is kept.

`audit_dashboard` writes an HTML note under `reports/`. `audit_devis_pdf` writes a PDF. On a devis, a user audit flag wins (`audit_source` = `demande`). Otherwise the stored prediction is the flag (`audit_source` = `submission`).

## Providers

| `LLM_PROVIDER` | Chain |
| --- | --- |
| unset or `ollama` | `OllamaProvider`, then `NullProvider` |
| `nvidia` | `NvidiaProvider`, then `OllamaProvider`, then `NullProvider` |
| `none` | `NullProvider` only |

Default when the variable is unset: Ollama. `none` is rules mode: template sentences, no model call.

NVIDIA is optional. The client sends `POST {NVIDIA_BASE_URL}/chat/completions` with `requests`. The `openai` package is not used. Routing and phrasing use temperature 0, one system message, and `stream` false. A missing key or a missing `NVIDIA_ROUTER_MODEL` fails with a message that names the variable and does not call the network. If `NVIDIA_PHRASE_MODEL` is empty, the router model is reused. No model id is hardcoded.

HTTP 429 is retried with exponential backoff and jitter (`NVIDIA_MAX_RETRIES`, default 3). `NVIDIA_TIMEOUT` is in seconds (default 60).

### Privacy

Only the question, the system instruction, and the tool JSON are sent to NVIDIA. A payload that contains the raw CSV header is refused. Full frames are not sent. Rate limits depend on the account and the model. They are not fixed in this repository.

### Variables

| Variable | Role |
| --- | --- |
| `LLM_PROVIDER` | `ollama` (default), `nvidia`, or `none` |
| `NVIDIA_API_KEY` | Bearer token. Empty when unused. |
| `NVIDIA_ROUTER_MODEL` | Routing model. Required for NVIDIA. |
| `NVIDIA_PHRASE_MODEL` | Phrasing model. Falls back to the router model. |
| `NVIDIA_BASE_URL` | Default `https://integrate.api.nvidia.com/v1` |
| `NVIDIA_TIMEOUT` | Seconds. Default 60. |
| `NVIDIA_MAX_RETRIES` | Extra attempts after HTTP 429. Default 3. |
| `OLLAMA_MODEL` | Default `llama3.2` |
| `OLLAMA_HOST` | Default `http://localhost:11434` |
| `OLLAMA_TIMEOUT` | Seconds. Default 60. |

Copy `.env.example` to `.env`. `.env` stays out of git. `scripts/list_nvidia_models.py` prints model ids from `GET /v1/models` and does not print the key. Stage 4 did not run that script.

## Recorded comparison

`reports/agent_eval_providers.md`. Same 10 questions. Fallback off. A figure that was not measured is `not run`.

| Provider | Model | Grounded answers | Routing | Median latency (s) | HTTP 429 |
| --- | --- | --- | --- | --- | --- |
| none | rules | 10/10 = 100.0% | 10/10 = 100.0% | 0.003794 | 0 |
| ollama | llama3.2 | not run | not run | not run | not run |
| nvidia | router `nvidia/nemotron-3.5-bolt-e4b`; phrase `nvidia/nemotron-3.5-lightning-30b-a3b` | 10/10 = 100.0% | 10/10 = 100.0% | 18.382405 | 0 |

That NVIDIA run set `NVIDIA_TIMEOUT` to 120 seconds. The code default is 60. Ollama was not accepting connections at `localhost:11434`. No HTTP 429 occurred. Stage 4 did not repeat the live call.

```powershell
.\.venv\Scripts\python.exe -m agent.eval_agent --provider none --report reports/agent_eval_providers.md
```

Adding `--provider ollama` or `--provider nvidia` calls that provider. Pytest does not.

## Check

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Stage 4: 68 passed, 0 failed, Python 3.11.9. The tests mock HTTP.

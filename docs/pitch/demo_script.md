# Demo script

**Duration target:** 8–12 minutes with Q&A buffer. **Do not** leave Streamlit running after the demo.

**Prerequisites:** `.venv`, `pip install -r requirements.txt`, official CSVs and `submission.csv` present. Optional: Ollama on `localhost:11434` for live LLM; otherwise the agent falls back to **rules mode** (still grounded).

## 0. Trust anchors (30 s)

- Show `submission.csv` header: `sample_id`, `score`, `rank`, `prediction`.
- Run: `python scripts/validate_submission.py` → expect success message for 600 rows.
- State: evaluation file has **no** `target`; we do not refit on it.

## 1. CLI sanity (1 min)

```powershell
.\.venv\Scripts\python.exe scripts\run_cli.py
```

- Train-only day split report, then top 10 evaluation scores by rank.
- No metric computed on the evaluation file.

## 2. App — ranked audit list (3 min) — port **8501**

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501 --server.headless true
```

**Show:**

1. Table sorted like `submission.csv` (read-only).
2. Contribution bars for top ranks (frozen coefficients in `agent/logistic_params.json`).
3. Capacity slider — default 150 audits on 1500 OOF rows; mention **60 audits** as a Monday scenario computed on past OOF data (precision 1.0, recall 0.088…, lift 2.206… in `docs/_internal/_facts.json`) — crew size is a hypothesis for SOUBAI Zakaria.
4. Optional: manual shift form — probability in `[0, 1]`, prediction at 0.5.

**Say:** “The score is audit priority, not an automatic stop.”

Stop app when done (Ctrl+C).

## 3. Agent — explain a row (3 min) — port **8502**

```powershell
.\.venv\Scripts\python.exe -m streamlit run agent/dashboard.py --server.port 8502 --server.headless true
```

**Suggested prompts (tools return JSON; LLM or rules phrase only):**

- “Top 5 shifts to audit today.” → `top_k`
- “Explain shift `energy-loss-2247`.” → `explain_row` (high score example from facts)
- “Compare segments for audit priority.” → `compare_segments`
- Optional: `audit_devis_pdf` — human flag on a devis

**Show** provider tag in the answer, e.g. `[provider: rules]` or Ollama/NVIDIA if configured.

**Say:** Numbers in the answer must come from tool JSON; ungrounded numbers are dropped.

Stop dashboard when done.

## 4. Tests & CI (1 min)

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

- **68** tests, no network (mocked HTTP).
- Point to `.github/workflows/ci.yml` on `main`.

## 5. What we do not demo as product

- Real-time ingestion, rule gates, HITL on live signals — perspective only: [docs/product/PERSPECTIVE.md](../product/PERSPECTIVE.md).
- Plant shutdown or OPC/SCADA integration — not in repo.

## Fallback if Streamlit fails

Walk through `README.md` diagram PNGs under `docs/img/` and run `python -m agent.cli` with one `explain_row` question (non-interactive tooling via tests or pre-copied JSON from `agent/tools.py`).

## After demo

```powershell
# Confirm deliverable unchanged (optional, for jury)
Get-FileHash submission.csv -Algorithm SHA256
```

Expected sha256: `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842`.
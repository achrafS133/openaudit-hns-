# Release Readiness Checklist — OpenAudit-HNS

Stage 7, Final QA. Documentation and verification only. No code, data, or `submission.csv` change.
Every item below was verified against the files on disk on 2026-11-30 (branch `chore/final-qa`, from `main` tip `5b3fc1f`).

`submission.csv` sha256, recorded before and after this QA pass:
`656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` — **unchanged**.

## Pass/fail table

| # | Item | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Test suite green | PASS | `.venv\Scripts\python.exe -m pytest -q` → `68 passed in 18.67s`. Tests mock the network. |
| 2 | Submission validator | PASS | `.venv\Scripts\python.exe scripts\validate_submission.py` → exit `0`, `submission.csv: 600 rows, ranks and predictions match the score rule.` |
| 3 | `submission.csv` sha256 unchanged | PASS | `656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842` before and after. |
| 4 | `requirements.txt` pins present | PASS | 10 packages, all `==` pinned (numpy 2.4.6, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, streamlit 1.67.0, requests 2.34.2, pytest 9.2.0, fpdf2 2.9.0, jupyter 1.1.1, ipykernel 7.4.0). |
| 5 | README length under ~450 lines | PASS | `README.md` single English README (see line count at release commit). |
| 6 | Hero + key results above the fold | PASS | `README.md` opens with `banner.svg?v=2` hero, one-line value proposition, then the `KEY RESULTS` cross-validation table. FR mirror equivalent. |
| 7 | Markdown relative links/images resolve | PASS | Automated check across all tracked `.md`: 87 relative links/images checked, 0 broken. |
| 8 | README EN/FR parity | PASS | Same section anchors, same ground-truth numbers, equivalent bilingual content; both link to each other. |
| 9 | LICENSE (MIT, both authors) | PASS | MIT text; `Copyright (c) 2026 ER-RAHOUTI Achraf and SOUBAI Zakaria`. |
| 10 | CITATION.cff correct | PASS | Authors ER-RAHOUTI Achraf (LinkedIn approved URL, alias achrafS133) and SOUBAI Zakaria (LinkedIn approved URL); license MIT. |
| 11 | CODEOWNERS | PASS | `* @achrafS133` (ER-RAHOUTI Achraf owns code; consistent with rules). |
| 12 | CONTRIBUTING.md | PASS | Owners table with both authors and approved LinkedIn URLs; ground rules, checks, Conventional Commits; sha256 noted. |
| 13 | `.env` gitignored; no committed secrets | PASS | `.gitignore` lists `.env`; `.env` not tracked. Secret scan across tracked files: 0 hits (no `nvapi-` keys, no inline API keys). |
| 14 | `.env.example` has empty `NVIDIA_API_KEY` | PASS | `NVIDIA_API_KEY=` (empty). Provider defaults to `ollama`. |
| 15 | `docs/_internal/_facts.json` consistent with `reports/cv_metrics.csv` | PASS | README key-results (logistic precision@10 0.98 ±0.0298, recall@10 0.2164 ±0.0097, lift@10 2.1639 ±0.0965; dummy 0.4667 / 0.1031 / 1.0313) match `_facts.json` and `reports/cv_metrics.csv` exactly. |
| 16 | CI workflow runs pytest + validator | PASS | `.github/workflows/ci.yml` on push/PR to `main`: setup Python 3.11, install `requirements.txt`, run `python -m pytest -q`, then `python scripts/validate_submission.py`. |
| 17 | No absolute local paths in tracked files | PASS | `git grep` for `c:\Users\MSI` across tracked files (excluding `.cursor/`): 0 hits. |
| 18 | Confidentiality — no prior-report architecture in public docs | PASS | Scan of tracked docs for prior smart-campus terms (EMQX, MinIO, Medallion, digital twin, OPC/SCADA, UM6P, SDIA, LangGraph, BigQuery, MLflow, …): only generic "not in this repo / not shipped" denials in `docs/PERSPECTIVE*.md` and `docs/pitch/*`; notebook source cells have 0 hits (earlier matches were base64 plot data). |
| 19 | `docs/_private` gitignored | PASS | `.gitignore` lists `docs/_private/`; `REALTIME_ARCHITECTURE_BRIDGE.md` and `realtime-openaudit-bridge.mmd` are untracked. |
| 20 | `docs/product/PERSPECTIVE.md` generic only | PASS | Forward-view, not-shipped framing; prior work described without reproducing architecture, figures, or report text. |
| 21 | Mermaid diagrams present | PASS | 6 tracked `.mmd` under `docs/architecture/diagrams/`: architecture, agent-sequence, ml-pipeline, provider-chain, human-validation, schema. |
| 22 | Architecture figures linked | PASS | `docs/img/architecture_dark.svg` (default, minimal dark) and `docs/img/openaudit_architecture.png` (Eraser render) linked from both READMEs; agent-sequence PNG linked. |
| 23 | `banner.svg` minimal dark bilingual | PASS | Near-black `#0a0a0b`, white title "OpenAudit-HNS", EN + FR subtitles ("Mission Control · Energy drift ranking" / "Classement des dérives énergétiques"). |
| 24 | LLM-never-computes framing intact | PASS | README, PERSPECTIVE, `_facts.json`, CONTRIBUTING all state the LLM routes/phrases only; Python computes scores, ranks, metrics. |
| 25 | App screenshots `docs/img/app-*.png` | OPEN (not a failure) | No `app-*.png` captured. Tracked as a known open item below; does not block the deliverable. |

## Notes for the user to confirm

- **Author GitHub URL for SOUBAI Zakaria.** `README.md` links SOUBAI Zakaria to `https://github.com/zsoubai-eng` alongside the approved LinkedIn URL. `.cursor/rules/openaudit.mdc` lists only a LinkedIn URL for SOUBAI Zakaria. This GitHub handle was a deliberate, recorded decision in a prior stage (`docs/_internal/_progress.md`: "GitHub links for both authors; Soubai `https://github.com/zsoubai-eng`") and is already on `main`. It was left unchanged in this QA pass to avoid undoing an approved prior change without a GO. Please confirm this handle is correct, or say the word and it will be removed from the public docs. `LICENSE`, `CITATION.cff`, `CODEOWNERS`, and `CONTRIBUTING.md` use only the rule-approved URLs.

## Known limitations / open items

- **App screenshots not captured.** `docs/img/app-*.png` do not exist. Capturing them requires launching Streamlit, which was intentionally not done in this QA pass. Known open item, not a failure.
- **Mermaid compile optional.** `mmdc` is not installed; the `.mmd` sources are the source of truth and render on GitHub. Pre-compiling to SVG/PNG is optional.
- **Ollama live run not executed.** The local LLM run was not performed; the agent eval on record uses the rules provider and a prior NVIDIA run. No network calls in tests.
- **SOUBAI Zakaria email absent by design.** No email address is published for either author; only approved LinkedIn (and, pending confirmation, the GitHub handle above) are used.
- **Crew-size and audit playbook are heuristics.** `docs/product/AUDIT_PLAYBOOK.md` and any crew-size figures are heuristics to validate with SOUBAI Zakaria, not model results.

## Release gate

No release was tagged and no merge to `main` was performed in this stage. Branch `chore/final-qa`
may be pushed to origin. Tagging or releasing requires the user's explicit GO per the project rules.

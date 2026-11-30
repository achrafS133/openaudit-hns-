# Real-time architecture bridge (perspective, not shipped)

This note links **prior work** by [ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/) (Master SDIA smart-campus report, image-only named PDF on disk) to **OpenAudit-HNS** (`openaudit-hns-`). Nothing in this file is shipped in the challenge repository unless it appears in `requirements.txt` or source code.

## PDF extraction status

| Item | Status |
| --- | --- |
| Named image-only PDF (78 pages, author ER-RAHOUTI Achraf) | **not verified** for machine text: image-only export (`Microsoft: Print To PDF`, embedded title `main.pdf`). `pypdf`, `pdfminer.six`, and `pdftotext` returned no usable body text. |
| Architecture facts below | Sourced from a **sibling** file `main.pdf` in the same local folder (77 pages, full text layer). **Sameness to the named image-only PDF is not verified** (page count differs by one). |

## What the prior report describes (from readable text)

**Title (cover):** *Plateforme Intelligente et Temps Réel de Supervision et d’Optimisation Énergétique d’un Smart Campus basée sur le Jumeau Numérique et le MLOps*.

**Institutions:** Université Mohammed VI Polytechnique (UM6P), DEO / équipe **AIDA** (stage); diplôme **Master SDIA**, Faculté des Sciences **Moulay Ismail** (UMI). Encadrement: Pr. Ali Oubelkacem, M. Khalid Baba (industrial).

**Problem (Introduction Générale, Chapitre 1):** fragmented campus energy data, no closed MLOps loop, weak readability for **décideurs**; need to anticipate load, detect anomalies, and support decisions on a dynamic smart campus (digital uses, HVAC, heterogeneous occupancy).

**Report structure (Table des matières):** Introduction Générale; **Chapitre 1 — Contexte Général du Projet**; **Chapitre 2 — État de l’Art** (IoT ingestion, Medallion, ML forecasting & anomalies, RAG / multi-agent, visualization); **Chapitre 3 — Architecture** (system design and implementation); Conclusion.

### Architecture components (Chapitre 3 — §3.2 Vue d’ensemble, Table 3.1)

Eight functional layers, hybrid **local Docker Compose** demo and documented **cloud** trajectory (Pub/Sub, Cloud Storage, Cloud Run — see report §3.2):

| Layer | Technologies (report) | Role |
| --- | --- | --- |
| Edge IoT | MQTT, EMQX, simulateur | Simulated / replay telemetry |
| Ingestion | Apache Kafka | Durable event log, decouple, replay |
| Lakehouse | Medallion, Parquet, PySpark, MinIO | Bronze → Silver → Gold |
| ML | LightGBM, Isolation Forest | Hourly forecast, anomaly detection |
| MLOps | MLflow, CI | Experiments, registry, production promotion |
| Serving | FastAPI | Forecast, anomaly, drift endpoints |
| Observability | Prometheus, Grafana | Latency, availability |
| Restitution | Power BI, React portail, assistant RAG (LangGraph multi-agents) | Executive BI, ops monitoring, conversational access |

**Data flow (figures 3.1–3.3, §3.4):** MQTT publishers → EMQX → Kafka topics (e.g. `raw_consumption`, `raw_weather`) → Medallion refinement → Gold features → training / MLflow → FastAPI serving → Grafana/Prometheus and Power BI / portail / assistant.

**Digital twin:** `um6p_hourly_timeline.csv` from ASHRAE GEP III profiles, Open-Meteo (Benguerir), ENTSO-E context — **not** certified UM6P meters (confidentiality constraint, §3.4.1).

**ML/AI (report):** comparative gradient boosting (LightGBM retained — WAPE 2.07 %, RMSE 6.53 kW, R² 0.96 in Résumé); Isolation Forest anomalies; drift monitoring (PSI) via MLflow; **LangGraph** multi-agent RAG assistant (“Brain”).

**Human roles (report):** **décideurs** (Power BI), technical teams (Grafana/Prometheus), **utilisateurs** of the unified Command Center portail; jury/demo operators — not an automated shutdown loop.

**Chapitre 2** also discusses Lambda vs Kappa vs Medallion+Kafka/MQTT; **OPC/SCADA** is **not** named in the extracted text (not verified elsewhere in the unreadable PDF).

## What OpenAudit-HNS ships today

See `docs/diagrams/architecture.mmd` and `README.md`:

- Batch CSVs (`energy_shifts_train.csv`, `energy_shifts_evaluation.csv`).
- Calibrated **logistic regression**, day-blocked CV, `submission.csv` ranking.
- Streamlit app (8501), agent dashboard (8502) with **deterministic** Python tools (LLM routes only).
- Synthetic challenge data; human auditor in the app; no Kafka, MQTT, EMQX, or OPC in `requirements.txt`.

**SOUBAI Zakaria** owns process framing and HITL validation for this challenge (`docs/AUDIT_PLAYBOOK.md` — heuristics to validate, not model output).

## Suggested integration points (perspective)

| Prior work (real-time path) | OpenAudit (batch path) | Integration idea |
| --- | --- | --- |
| Kafka / MQTT event bus | Frozen shift files | New shift window → feature row → same scoring contract as `src/model.py` |
| Gold feature store | Train/eval CSV schema | Map campus hourly features to shift-level `consumption_gap_pct`, `idle_time_pct`, `load_variability_pct`, `segment` (heuristic — validate with SOUBAI Zakaria) |
| FastAPI serving scores | `submission.csv` rank refresh | Periodic or on-event rank update; versioned artifact |
| Isolation Forest / drift alerts | Agent `explain_row` | Route high-priority events to agent tools + human gate |
| Power BI / Grafana | Streamlit + agent UI | Split executive vs ops surfaces; keep audit confirm/dismiss human |
| LangGraph RAG assistant | Ollama/NVIDIA agent | Same rule: LLM phrases; tools compute numbers |

Label any shop-floor alert wording **heuristics to validate with SOUBAI Zakaria**.

## Diagram

Source of truth: `docs/diagrams/realtime-openaudit-bridge.mmd`.
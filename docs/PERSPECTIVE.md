# Perspective: from ranked batch scores to real-time automation (not shipped)

**Perspective (not shipped).** This document is a forward view. It does not describe code in this repository today.

## Batch path shipped today

OpenAudit-HNS is **batch**: train on `energy_shifts_train.csv`, score the evaluation file, rank into `submission.csv`, review in the Streamlit app on port **8501**, and ask the agent about rows from that file on port **8502**. There is no live tag stream, no message bus, and no OPC/SCADA connector in this repo. The LLM routes tools and phrases answers; it does not compute scores or ranks.

## Forward view (not shipped)

Industrial monitoring often moves from **periodic shift review** toward **event-driven triage**: ingest signals as they arrive, apply rules or models, and surface exceptions while a human still confirms or dismisses them. This project is the **ranking and explainability layer** on frozen shift files: calibrated probabilities, audit priority, deterministic explanations, and human-in-the-loop flags on devis.

A plausible next step—outside this repository—includes **streaming ingestion**, **rule gates**, and **HITL checkpoints** on live signals. Those checkpoints would call the same scoring and explanation tools on each new window, without removing the person from the decision.

The CSVs in this challenge are **synthetic** and the target is **simulated**. Model behaviour on real plant data is out of scope here. Faster alerts only help if domain checks stay trustworthy. **SOUBAI Zakaria** frames energy drifts, audit priorities, and the words of the human path; `docs/AUDIT_PLAYBOOK.md` remains **heuristics to validate with him**, not model output. Pairing batch ranking with real-time automation is complementary: ML narrows where to look; process engineering decides what to stop, fix, or dismiss on the shop floor.

## Local automation (not shipped)

None of the following is implemented today. It is a **perspective** on how this repository's batch path could be made easier to re-run locally, without changing what the model does or removing the person from the loop.

- **Scheduled re-scoring.** A small scheduled job — a `Makefile` target, a `cron` entry on Linux/macOS, or a Windows Task Scheduler task — could re-run scoring and then `scripts/validate_submission.py` whenever a new shift file arrives. The output stays the same `submission.csv` contract (`sample_id`, `score`, `rank`, `prediction`); the schedule only decides *when* the existing batch runs, never *what* it computes.
- **One-command local run.** The app (port **8501**) and the agent dashboard (port **8502**) could be packaged with **Docker** so a reviewer starts everything with a single command on their own machine. This is purely a packaging convenience around the current code.
- **Still human-in-the-loop.** Any scheduled or containerized run would still only *rank and explain*. A person reads the ranking, confirms or dismisses each flagged shift, and **SOUBAI Zakaria** validates the shop-floor wording. The LLM continues to only route tools and phrase answers; the deterministic Python tools compute every score, rank, and number.

## Cloud deployment (not shipped, illustrative)

Also a **perspective only**, and **not shipped**. If this project were ever moved off a laptop, the *same batch pipeline and Streamlit surfaces* could run on a **managed container runtime** instead of local processes, with input CSVs and `submission.csv` kept in **object storage** and re-scoring triggered on a schedule.

As a **generic illustration** — not a committed design, and not derived from any other project — a cloud of this kind (for example GCP) might use a managed container host such as **Cloud Run** for the app and agent surfaces and **Cloud Storage** for the input files and `submission.csv`. These are named only as everyday examples of the two generic building blocks (a container runtime and object storage); any equivalent cloud would do, and nothing here is built or configured.

What would **not** change:

- The data is **synthetic** and the target is **simulated**. There is **no real plant integration**, no live tag stream, and no connection to control systems.
- There is **no automatic line shutdown**. The system ranks and explains; a **person decides** what to audit, stop, fix, or dismiss.
- The LLM still only routes and phrases; deterministic Python tools still compute every number; **SOUBAI Zakaria** still validates audit wording.

## Real-time data (perspective, not shipped)

Also a **perspective only**, and **not shipped** — nothing here is implemented today. This is the current **batch** path extended conceptually to event-driven data, using only **generic, vendor-neutral** building blocks. No specific product, stack, or topology is implied.

The generic flow, drawn in [`docs/img/realtime_perspective_dark.svg`](img/realtime_perspective_dark.svg) (Mermaid source [`docs/diagrams/realtime-perspective.mmd`](diagrams/realtime-perspective.mmd); Eraser DSL [`docs/diagrams/realtime_perspective.eraser`](diagrams/realtime_perspective.eraser)):

![OpenAudit real-time perspective — generic, not-shipped flow (Eraser render)](img/realtime_perspective_eraser.png)

*Eraser render (generic, perspective / not shipped) of the same flow — [`docs/img/realtime_perspective_eraser.png`](img/realtime_perspective_eraser.png), generated from the Eraser DSL [`docs/diagrams/realtime_perspective.eraser`](diagrams/realtime_perspective.eraser) ([workspace](https://app.eraser.io/workspace/NZV89msO10kMmA21q9g1)).*

- **New shift signals arrive over time** through a generic *event source / shift stream*.
- A generic *stream ingestion / message queue* buffers those events.
- A generic *stream processor* builds the **same feature row schema** the batch model already uses: `consumption_gap_pct`, `idle_time_pct`, `load_variability_pct`, `segment`.
- The **same calibrated scoring + ranking contract** OpenAudit already ships (`src/model.py`) scores each new window into a refreshed `submission.csv`-style ranking (`sample_id`, `score`, `rank`, `prediction`).
- A generic *model/scoring service* plus the **deterministic explanation tools** (the agent tools) surface the result; as everywhere else, the **LLM only routes and phrases**, and Python computes every number.
- Results land on the **existing Streamlit app (8501)** / **agent (8502)** or any generic dashboard.
- **Human-in-the-loop remains**: a person confirms or dismisses each flagged window. There is **no automatic line shutdown** — a person decides.
- Optionally, the same pipeline could run on a generic **cloud runtime** (a managed container service plus object storage; GCP named only as an everyday illustration, consistent with the *Cloud deployment* section above).

As with the rest of this document, the data is **synthetic**, the target is **simulated**, there is **no real plant integration**, and **none of this is implemented today**.

## Separate smart-campus prior work (not in this repository)

[ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/) worked on a separate **smart-campus energy** project as academic prior work. It is **not part of** [openaudit-hns-](https://github.com/achrafS133/openaudit-hns-) and is **not shipped** here. This public documentation does not reproduce architecture details, figures, or report text from that project.

A plausible complement—not a merge today—would connect **event-driven ingestion** to the **same ranking and explanation contract** OpenAudit already ships: refresh scores on each new shift window, route exceptions through **human-in-the-loop** confirm/dismiss, and keep **SOUBAI Zakaria** as validator for any shop-floor wording.

Français: [PERSPECTIVE.fr.md](PERSPECTIVE.fr.md).
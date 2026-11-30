# Perspective: from ranked batch scores to real-time automation (not shipped)

**Perspective (not shipped).** This document is a forward view. It does not describe code in this repository today.

## Batch path shipped today

OpenAudit-HNS is **batch**: train on `energy_shifts_train.csv`, score the evaluation file, rank into `submission.csv`, review in the Streamlit app on port **8501**, and ask the agent about rows from that file on port **8502**. There is no live tag stream, no message bus, and no OPC/SCADA connector in this repo. The LLM routes tools and phrases answers; it does not compute scores or ranks.

## Forward view (not shipped)

Industrial monitoring often moves from **periodic shift review** toward **event-driven triage**: ingest signals as they arrive, apply rules or models, and surface exceptions while a human still confirms or dismisses them. This project is the **ranking and explainability layer** on frozen shift files: calibrated probabilities, audit priority, deterministic explanations, and human-in-the-loop flags on devis.

A plausible next step—outside this repository—includes **streaming ingestion**, **rule gates**, and **HITL checkpoints** on live signals. Those checkpoints would call the same scoring and explanation tools on each new window, without removing the person from the decision.

The CSVs in this challenge are **synthetic** and the target is **simulated**. Model behaviour on real plant data is out of scope here. Faster alerts only help if domain checks stay trustworthy. **SOUBAI Zakaria** frames energy drifts, audit priorities, and the words of the human path; `docs/AUDIT_PLAYBOOK.md` remains **heuristics to validate with him**, not model output. Pairing batch ranking with real-time automation is complementary: ML narrows where to look; process engineering decides what to stop, fix, or dismiss on the shop floor.

## Separate smart-campus prior work (not in this repository)

[ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/) worked on a separate **smart-campus energy** project as academic prior work. It is **not part of** [openaudit-hns-](https://github.com/achrafS133/openaudit-hns-) and is **not shipped** here. This public documentation does not reproduce architecture details, figures, or report text from that project.

A plausible complement—not a merge today—would connect **event-driven ingestion** to the **same ranking and explanation contract** OpenAudit already ships: refresh scores on each new shift window, route exceptions through **human-in-the-loop** confirm/dismiss, and keep **SOUBAI Zakaria** as validator for any shop-floor wording.

Français: [PERSPECTIVE.fr.md](PERSPECTIVE.fr.md).
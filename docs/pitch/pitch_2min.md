# Pitch (~2 minutes)

**Speakers:** ER-RAHOUTI Achraf (build) and SOUBAI Zakaria (process). Adjust timing in rehearsal.

---

**Hook (15 s)**  
A process owner cannot audit every shift. With 600 evaluation shifts and limited crew time, the question is not “is there a drift somewhere?” but “which shifts deserve attention first?”

**Problem & data (20 s)**  
This is the Dislog / DMD Mission Control challenge: energy drift ranking on **synthetic** shift files and a **simulated** target. We treat it honestly — metrics describe cross-validation on past training days, not a plant trial.

**What we ship (35 s)**  
A **calibrated logistic** model scores each evaluation shift, writes `submission.csv` (probability, rank, yes/no at **0.5**), and never uses the evaluation file for training or metrics. On day-blocked CV, ranking by score beats a prior dummy at the top 10% of each fold: precision@10 **0.98** (std 0.0298) vs **0.4667** for the dummy, lift@10 **2.1639** vs **1.0313** — from `reports/cv_metrics.csv`.

**How a human works (25 s)**  
Streamlit on port **8501** shows the ranked list, capacity curve, and contributions. Port **8502** is an agent that **routes** Python tools and **phrases** JSON answers — the LLM does not compute scores or ranks. A person confirms or dismisses; the score does not stop a line.

**Process angle (15 s)**  
SOUBAI Zakaria frames drifts, audit priorities, and shop-floor language. The three-signal checklist in `docs/product/AUDIT_PLAYBOOK.md` is a draft for him to validate — not model output.

**Close (10 s)**  
OpenAudit-HNS is operate-and-optimize on the list: ML narrows where to look; engineering decides what to do on the floor. Repo: [openaudit-hns-](https://github.com/achrafS133/openaudit-hns-). Built by a data/AI engineer and a process engineer: where ML meets the shop floor.
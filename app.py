"""Streamlit demo: ranked audit list from submission.csv, plus a manual shift."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.model import (
    fit_calibrated_logistic,
    load_shift_tables,
    missing_official_message,
    predict_labels,
    predict_scores,
    project_root,
)

DATA_DIR = Path(__file__).resolve().parent / "data"
ROOT = project_root()


def main() -> None:
    st.set_page_config(page_title="Dérives énergétiques · Audit", layout="wide")
    st.title("Détecter les dérives énergétiques")
    st.markdown(
        "Prioriser les **shifts** à auditer avant surconsommation. "
        "**Décision humaine** obligatoire — pas d’arrêt automatique de ligne."
    )
    message = missing_official_message(DATA_DIR)
    if message:
        st.error(message)
        st.stop()
    try:
        train, _evaluation = load_shift_tables(DATA_DIR)
    except (FileNotFoundError, ValueError) as exc:
        st.error(str(exc))
        st.stop()

    submission_path = ROOT / "submission.csv"
    if not submission_path.is_file():
        st.error("submission.csv est absent. Le classement n'est pas recalculé ici.")
        st.stop()
    submission = pd.read_csv(submission_path)
    st.subheader("Liste priorisée (submission.csv)")
    st.caption("Rang et score lus dans submission.csv. Cette page ne réécrit pas le fichier.")
    st.dataframe(
        submission.sort_values("rank"),
        width="stretch",
        hide_index=True,
    )

    cv_path = ROOT / "reports" / "cv_metrics_flat.csv"
    st.subheader("Validation croisée (jours bloqués, 5 plis)")
    if cv_path.is_file():
        st.dataframe(pd.read_csv(cv_path), width="stretch", hide_index=True)
    else:
        st.warning("reports/cv_metrics_flat.csv est absent. Lancez python scripts/export_cv.py.")

    st.subheader("Tester un shift (entrée fictive)")
    with st.form("shift"):
        segment = st.selectbox("Segment", ["ligne_A", "ligne_B", "ligne_C"])
        gap = st.number_input("consumption_gap_pct", 0.0, 100.0, 50.0, 0.1)
        idle = st.number_input("idle_time_pct", 0.0, 100.0, 30.0, 0.1)
        load_var = st.number_input("load_variability_pct", 0.0, 100.0, 40.0, 0.1)
        submitted = st.form_submit_button("Calculer le risque")
    if submitted:
        model = fit_calibrated_logistic(train)
        row = pd.DataFrame(
            [
                {
                    "sample_id": "manual-demo",
                    "segment": segment,
                    "consumption_gap_pct": gap,
                    "idle_time_pct": idle,
                    "load_variability_pct": load_var,
                }
            ]
        )
        score = float(predict_scores(model, row)[0])
        label = str(predict_labels([score])[0])
        st.success(
            f"Probabilité {score:.4f} dans [0, 1]. "
            f"Proposition : **{label}** au seuil 0,5. "
            "Validation humaine requise — le score ne stoppe pas une ligne."
        )


if __name__ == "__main__":
    main()

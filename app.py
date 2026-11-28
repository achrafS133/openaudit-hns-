"""Streamlit demo: energy drift audit prioritization (Dislog / DMD challenge)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.data_gen import generate
from src.pipeline import (
    baseline_predict,
    fit_ml,
    load_tables,
    metrics,
    predict_ml,
    top_audit_list,
)

DATA_DIR = Path(__file__).resolve().parent / "data"


def ensure_data() -> None:
    train_path = DATA_DIR / "energy_shifts_train.csv"
    eval_path = DATA_DIR / "energy_shifts_evaluation.csv"
    if not train_path.exists() or not eval_path.exists():
        generate(DATA_DIR)
    st.sidebar.caption(
        "Remplacez les CSV par l’export Mission Control (mêmes noms de colonnes)."
    )


def main() -> None:
    st.set_page_config(page_title="Dérives énergétiques · Audit", layout="wide")
    st.title("Détecter les dérives énergétiques")
    st.markdown(
        "Prioriser les **shifts** à auditer avant surconsommation. "
        "**Décision humaine** obligatoire — pas d’arrêt automatique de ligne."
    )
    ensure_data()
    train, evaluation = load_tables(DATA_DIR)

    method = st.radio(
        "Méthode",
        options=("ml", "baseline"),
        format_func=lambda x: "Modèle ML (logistic regression)" if x == "ml" else "Baseline explicable (règles)",
        horizontal=True,
    )

    if method == "baseline":
        pred_eval = baseline_predict(evaluation)
        scores = pd.Series(
            [
                70.0 if p == "yes" else 25.0
                for p in pred_eval
            ],
            index=evaluation.index,
        )
    else:
        pipe = fit_ml(train)
        pred_eval, scores = predict_ml(pipe, evaluation)

    m_eval = metrics(evaluation["target"], pred_eval)
    st.subheader("Évaluation honnête (fichier evaluation uniquement)")
    st.code(m_eval["report"])
    c1, c2, c3 = st.columns(3)
    c1.metric("Précision (yes)", f"{m_eval['precision_yes']:.2f}")
    c2.metric("Rappel (yes)", f"{m_eval['recall_yes']:.2f}")
    c3.metric("F1 (yes)", f"{m_eval['f1_yes']:.2f}")

    top_n = st.slider("Nombre de postes à auditer (priorité)", 5, 30, 15)
    audits = top_audit_list(evaluation, scores, pred_eval, method, top_n=top_n)
    st.subheader("Liste priorisée pour le responsable industriel")
    st.dataframe(
        pd.DataFrame([a.__dict__ for a in audits]),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Tester un shift (entrée fictive)")
    with st.form("shift"):
        segment = st.selectbox("Segment", ["ligne_A", "ligne_B", "ligne_C"])
        gap = st.number_input("consumption_gap_pct", 0.0, 100.0, 50.0, 0.1)
        idle = st.number_input("idle_time_pct", 0.0, 100.0, 30.0, 0.1)
        load_var = st.number_input("load_variability_pct", 0.0, 100.0, 40.0, 0.1)
        submitted = st.form_submit_button("Calculer le risque")
    if submitted:
        row = pd.DataFrame(
            [
                {
                    "sample_id": "manual-demo",
                    "observation_date": "2026-09-01",
                    "segment": segment,
                    "consumption_gap_pct": gap,
                    "idle_time_pct": idle,
                    "load_variability_pct": load_var,
                    "target": "no",
                    "split": "demo",
                }
            ]
        )
        if method == "baseline":
            pred = baseline_predict(row).iloc[0]
            score = 70.0 if pred == "yes" else 25.0
        else:
            pipe = fit_ml(train)
            pred, score_s = predict_ml(pipe, row)
            pred = pred.iloc[0]
            score = score_s.iloc[0]
        st.success(f"Risque {score}% · Proposition : **{pred}** → validation humaine requise.")

    with st.expander("Aperçu données (train)"):
        st.dataframe(train.head(20), use_container_width=True)


if __name__ == "__main__":
    main()
"""Streamlit demo: ranked audit list from submission.csv, plus a manual shift."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from agent.explain import load_params
from src.capacity import capacity_curve, load_oof, metrics_for_audit_count, oof_denominator
from src.model import (
    fit_calibrated_logistic,
    load_shift_tables,
    missing_official_message,
    predict_labels,
    predict_scores,
    project_root,
)
from src.ranking import cutoff_k
from src.segments import segment_reading, segment_shares
from src.shift_explain import explain_ranked_head
from ui.theme import hero_html, inject_theme

DATA_DIR = Path(__file__).resolve().parent / "data"
ROOT = project_root()
HEAD_LIMIT = 10


def _signal_chart(drivers: list[dict]) -> pd.DataFrame:
    labels = []
    for driver in drivers:
        if driver["feature"] == "segment":
            labels.append(f"segment ({driver['segment']})")
        else:
            labels.append(str(driver["feature"]))
    return pd.DataFrame(
        {
            "signal": labels,
            "contribution": [float(driver["contribution"]) for driver in drivers],
        }
    )


def _tab_ranking(submission: pd.DataFrame) -> None:
    st.subheader("Liste priorisée (submission.csv)")
    st.caption("Rang et score lus dans submission.csv. Cette page ne réécrit pas le fichier.")
    top = submission.sort_values("rank").head(25)
    st.metric("Shifts classés", f"{len(submission):,}".replace(",", " "))
    st.dataframe(
        submission.sort_values("rank"),
        width="stretch",
        hide_index=True,
    )
    queue_hint = top["prediction"].value_counts()
    if not queue_hint.empty:
        yes_n = int(queue_hint.get("yes", 0))
        st.caption(f"Aperçu des 25 premiers rangs : {yes_n} proposition(s) « yes » au seuil fichier.")


def _tab_drivers(submission: pd.DataFrame, evaluation: pd.DataFrame) -> None:
    st.subheader("Pourquoi ce shift ?")
    st.caption(
        "Dix premiers rangs au plus. Score et rang lus dans submission.csv. "
        "Chaque barre est coefficient × valeur standardisée, plus l'effet segment. "
        "Les paramètres gelés sont lus ; le modèle n'est pas réajusté."
    )
    try:
        params = load_params()
        limit = int(
            st.number_input(
                "Shifts en tête",
                min_value=1,
                max_value=min(HEAD_LIMIT, len(submission)),
                value=min(HEAD_LIMIT, len(submission)),
            )
        )
        explained = explain_ranked_head(submission, evaluation, params, limit=limit)
    except FileNotFoundError as exc:
        st.error(str(exc))
    except ValueError as exc:
        st.error(str(exc))
    else:
        for item in explained:
            st.markdown(
                f"**Rang {item['rank']}** · `{item['sample_id']}` · score {item['score']}"
            )
            chart = _signal_chart(item["contributions"])
            st.bar_chart(
                chart,
                x="signal",
                y="contribution",
                horizontal=True,
                sort=False,
            )


def _tab_capacity(oof: pd.DataFrame, n_shifts: int) -> None:
    st.subheader("Capacité d'audit")
    default_audits = min(n_shifts, cutoff_k(n_shifts, 0.10))
    audits = int(
        st.slider(
            "audits per day",
            min_value=1,
            max_value=n_shifts,
            value=default_audits,
        )
    )
    point = metrics_for_audit_count(oof, audits)
    st.caption(
        "These values are cross-validated on past data, not on the evaluation set. "
        f"Denominator: {int(point['denominator'])} rows in reports/oof_predictions.csv. "
        "The chosen count is divided by that denominator. "
        "A shift with no row in this file is absent because TimeSeriesSplit "
        "does not score the earliest training days."
    )
    m1, m2, m3 = st.columns(3)
    m1.metric("Precision", f"{point['precision']:.4f}")
    m2.metric("Recall", f"{point['recall']:.4f}")
    m3.metric("Lift", f"{point['lift']:.4f}")
    shown = pd.DataFrame(
        {
            "audit": [point["precision"], point["recall"], point["lift"]],
            "random_baseline": [
                point["baseline_precision"],
                point["baseline_recall"],
                point["baseline_lift"],
            ],
        },
        index=["precision", "recall", "lift"],
    )
    st.caption(
        f"audits {int(point['audits'])} / denominator {int(point['denominator'])} "
        f"= percent {point['percent']} (k = {int(point['k'])})."
    )
    st.dataframe(shown, width="stretch")
    curve = capacity_curve(oof).set_index("percent")
    st.line_chart(
        curve[
            [
                "precision",
                "recall",
                "lift",
                "baseline_precision",
                "baseline_recall",
                "baseline_lift",
            ]
        ]
    )


def _tab_lines(oof: pd.DataFrame) -> None:
    st.subheader("Charge d'audit par ligne")
    st.caption(
        "Frame: mean of per-fold shares in reports/oof_predictions.csv "
        "(retained model, day-blocked folds). Not the last fold only. "
        "Not one pooled ranking. Not the evaluation set. "
        "part_du_top_10 est la part moyenne de chaque ligne dans la liste auditée. "
        "precision_dans_le_top est le taux de yes de cette ligne à l'intérieur du top 10 %."
    )
    shares = segment_shares(oof)
    st.dataframe(shares, width="stretch")
    st.write(segment_reading(shares))


def _tab_cv() -> None:
    cv_path = ROOT / "reports" / "cv_metrics_flat.csv"
    st.subheader("Validation croisée (jours bloqués, 5 plis)")
    if cv_path.is_file():
        st.dataframe(pd.read_csv(cv_path), width="stretch", hide_index=True)
    else:
        st.warning("reports/cv_metrics_flat.csv est absent. Lancez python scripts/export_cv.py.")


def _tab_manual(train: pd.DataFrame) -> None:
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


def main() -> None:
    st.set_page_config(
        page_title="OpenAudit-HNS · Mission Control",
        page_icon="🛡️",
        layout="wide",
    )
    inject_theme()
    st.markdown(
        hero_html(
            "Open",
            "Audit-HNS",
            "Prioriser les shifts à auditer avant surconsommation — "
            "pas d'arrêt automatique de ligne.",
            "Rank shifts by audit priority · calibrated scores from submission.csv",
        ),
        unsafe_allow_html=True,
    )
    message = missing_official_message(DATA_DIR)
    if message:
        st.error(message)
        st.stop()
    try:
        train, evaluation = load_shift_tables(DATA_DIR)
    except (FileNotFoundError, ValueError) as exc:
        st.error(str(exc))
        st.stop()

    submission_path = ROOT / "submission.csv"
    if not submission_path.is_file():
        st.error("submission.csv est absent. Le classement n'est pas recalculé ici.")
        st.stop()
    submission = pd.read_csv(submission_path)

    oof_path = ROOT / "reports" / "oof_predictions.csv"
    try:
        oof = load_oof(oof_path)
        n_shifts = oof_denominator(oof)
        if n_shifts < 1:
            raise ValueError("The OOF file has no shifts, so the capacity denominator is 0.")
    except (FileNotFoundError, ValueError) as exc:
        st.error(str(exc))
        oof = None

    tab_rank, tab_drv, tab_cap, tab_lin, tab_cv, tab_man = st.tabs(
        [
            "Classement",
            "Explications",
            "Capacité",
            "Lignes",
            "CV",
            "Test shift",
        ]
    )
    with tab_rank:
        _tab_ranking(submission)
    with tab_drv:
        _tab_drivers(submission, evaluation)
    with tab_cap:
        if oof is not None:
            _tab_capacity(oof, n_shifts)
    with tab_lin:
        if oof is not None:
            _tab_lines(oof)
    with tab_cv:
        _tab_cv()
    with tab_man:
        _tab_manual(train)


if __name__ == "__main__":
    main()
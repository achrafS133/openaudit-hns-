"""Gains estimés en MAD selon le budget d'audit.

Page Streamlit ajoutée par SOUBAI Zakaria. Elle s'affiche dans le menu de
l'app principale ("streamlit run app.py"). Toutes les valeurs d'usine sont
des hypothèses saisies par l'utilisateur, pas des mesures.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.capacity import OOF_NAME, load_oof  # noqa: E402
from src.savings import PlantInputs, best_fraction, savings_at, savings_curve  # noqa: E402
from ui.theme import hero_html, inject_theme  # noqa: E402

st.set_page_config(page_title="Gains estimés · OpenAudit-HNS", layout="wide")
inject_theme()
st.markdown(
    hero_html(
        "Gains ",
        "estimés",
        "Budget d'audit et gain net en MAD — hypothèses saisies, pas des mesures usine.",
        "Illustrative ROI from OOF ranking recall · validate with plant meters",
        hitl="Hypothèses utilisateur · données synthétiques",
    ),
    unsafe_allow_html=True,
)

oof = load_oof(ROOT / "reports" / OOF_NAME)

with st.sidebar:
    st.header("Hypothèses d'usine")
    annual_gwh = st.number_input("Consommation annuelle (GWh)", 0.1, 500.0, 5.0, 0.5)
    price = st.number_input("Prix de l'énergie (MAD/kWh)", 0.0, 10.0, 1.2, 0.1)
    shifts = st.number_input("Shifts par an (toutes lignes)", 100, 100_000, 3 * 365 * 3, 100)
    excess = st.slider("Surconsommation d'un shift en dérive (%)", 1, 50, 15) / 100
    fix_rate = st.slider("Part de la dérive corrigée après audit (%)", 0, 100, 70) / 100
    audit_cost = st.number_input("Coût d'un audit terrain (MAD)", 0.0, 10_000.0, 150.0, 10.0)

inputs = PlantInputs(
    annual_kwh=annual_gwh * 1_000_000,
    price_mad_per_kwh=price,
    shifts_per_year=int(shifts),
    excess_pct=excess,
    fix_rate=fix_rate,
    audit_cost_mad=audit_cost,
)

fraction = st.slider("Part des shifts auditée (%)", 1, 100, 10) / 100
result = savings_at(oof, fraction, inputs)

st.caption(
    "Combien rapporte l'audit des shifts les plus risqués, net du coût des audits ? "
    "Le taux de dérive et le rappel viennent des scores hors-échantillon."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Shifts audités / an", f"{result['model_shifts_audited']:,.0f}".replace(",", " "))
c2.metric("Énergie récupérée", f"{result['model_kwh_recovered'] / 1000:,.0f} MWh".replace(",", " "))
c3.metric("Gain net / an", f"{result['model_net_mad']:,.0f} MAD".replace(",", " "))
c4.metric(
    "Gain vs audit au hasard",
    f"{result['gain_vs_random_mad']:,.0f} MAD".replace(",", " "),
)

curve = savings_curve(oof, inputs)
best = best_fraction(curve)
st.subheader("Gain net selon le budget d'audit")
chart = curve.assign(part_auditee=(curve["model_fraction"] * 100).round(0)).set_index("part_auditee")[
    ["model_net_mad", "random_net_mad"]
]
chart.columns = ["Classement du modèle", "Audit au hasard"]
st.line_chart(chart)
best_net = f"{best['net_mad']:,.0f}".replace(",", " ")
st.info(
    f"Avec ces hypothèses, le gain net est maximal en auditant environ "
    f"{best['fraction'] * 100:.0f} % des shifts : {best_net} MAD par an."
)

with st.expander("Méthode et limites"):
    st.markdown(
        f"""
- Énergie par shift = consommation annuelle / shifts par an.
- Shifts en dérive = shifts par an × taux de dérive ({result['prevalence']:.0%}, données d'entraînement).
- Dérives détectées = shifts en dérive × rappel au seuil choisi ({result['recall']:.0%} ici).
- Énergie récupérée = dérives détectées × énergie par shift × surconsommation × part corrigée.
- Gain net = énergie récupérée × prix − shifts audités × coût d'un audit.
- **Limites :** données synthétiques, cible simulée. Le taux de dérive réel d'une usine est
  probablement bien plus bas, ce qui réduit le gain. À recalibrer sur les compteurs du site
  pendant le pilote.
"""
    )
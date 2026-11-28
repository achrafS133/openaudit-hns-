"""Audit quote (devis). Quantities come from tools; unit effort and rate are user inputs."""

from __future__ import annotations

import html
from dataclasses import dataclass
from datetime import date as date_cls
from pathlib import Path

from agent.data import project_root
from agent.tools import ACTIONS, audit_dashboard

CURRENCY = "MAD"
EFFORT_BY_DRIVER = {
    "consumption_gap_pct": "Relevé compteur + ligne de base énergie",
    "idle_time_pct": "Revue arrêts / mise en veille",
    "load_variability_pct": "Analyse ordonnancement de charge",
}


@dataclass(frozen=True)
class DevisParams:
    """User assumptions. Never produced by the model."""

    hours_per_audit: float = 4.0
    hourly_rate: float = 350.0
    reference: str | None = None
    client: str = "Dislog / DMD"
    provider: str = "OpenAudit"


def _reference(scope: str, params: DevisParams) -> str:
    if params.reference:
        return params.reference
    tag = scope.replace("-", "") if scope != "all" else "GLOBAL"
    return f"OA-{tag}"


def build_devis(
    date: str | None = None,
    capacity: int = 3,
    params: DevisParams | None = None,
    output_dir: Path | None = None,
) -> dict:
    """Return the quote payload and write the HTML devis. Pure numbers plus user rates."""
    params = params or DevisParams()
    if params.hours_per_audit <= 0 or params.hourly_rate < 0:
        return {"error": "hours_per_audit must be > 0 and hourly_rate must be >= 0."}
    dashboard = audit_dashboard(date=date, capacity=capacity)
    if "error" in dashboard:
        return dashboard
    rows = dashboard["top_rows"]
    line_items = []
    for index, row in enumerate(rows, start=1):
        action = row.get("action", "")
        driver = next((key for key, value in ACTIONS.items() if value == action), "consumption_gap_pct")
        hours = params.hours_per_audit
        amount = hours * params.hourly_rate
        line_items.append(
            {
                "line": index,
                "sample_id": row["sample_id"],
                "segment": row["segment"],
                "score": float(row["score"]),
                "rank": int(row["rank"]),
                "prestation": EFFORT_BY_DRIVER.get(driver, "Vérification énergétique"),
                "action": action,
                "hours": hours,
                "amount": amount,
            }
        )
    total_hours = sum(item["hours"] for item in line_items)
    total_amount = sum(item["amount"] for item in line_items)
    scope = dashboard["date"] or "all"
    payload = {
        "reference": _reference(scope, params),
        "issued_on": date_cls.today().isoformat(),
        "client": params.client,
        "provider": params.provider,
        "scope": dashboard["date"] or "fenêtre d'évaluation",
        "capacity": dashboard["capacity"],
        "shifts_total": dashboard["count"],
        "mean_score": dashboard["mean_score"],
        "high_risk_share": dashboard["high_risk_share"],
        "hours_per_audit": params.hours_per_audit,
        "hourly_rate": params.hourly_rate,
        "currency": CURRENCY,
        "line_items": line_items,
        "total_hours": total_hours,
        "total_amount": total_amount,
    }
    destination = output_dir or (project_root() / "reports")
    destination.mkdir(parents=True, exist_ok=True)
    devis_file = destination / f"devis_{scope}.html"
    devis_file.write_text(_render_devis(payload), encoding="utf-8")
    try:
        payload["devis_path"] = str(devis_file.relative_to(project_root())).replace("\\", "/")
    except ValueError:
        payload["devis_path"] = str(devis_file)
    return payload


def _render_devis(payload: dict) -> str:
    def cell(value: object) -> str:
        return html.escape(str(value))

    def money(value: float) -> str:
        return f"{value:,.0f} {payload['currency']}".replace(",", " ")

    rows = []
    for item in payload["line_items"]:
        rows.append(
            "<tr>"
            f"<td>{item['line']}</td>"
            f"<td>{cell(item['sample_id'])}<br><small>{cell(item['segment'])} · rang {item['rank']} · score {item['score']:.3f}</small></td>"
            f"<td>{cell(item['prestation'])}<br><small>{cell(item['action'])}</small></td>"
            f"<td class=\"num\">{item['hours']:.1f} h</td>"
            f"<td class=\"num\">{money(item['amount'])}</td>"
            "</tr>"
        )
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8"/>
<title>Devis d'audit {cell(payload['reference'])}</title>
<style>
:root {{ color-scheme: light; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: "Segoe UI", Arial, sans-serif; background: #eef2f7; color: #152338; }}
.sheet {{ max-width: 860px; margin: 24px auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 10px 40px rgba(15,35,56,.12); }}
.head {{ display: flex; justify-content: space-between; align-items: flex-start; padding: 32px 40px; background: linear-gradient(135deg,#0f2744,#1f4e79); color: white; }}
.brand {{ font-size: 26px; font-weight: 700; letter-spacing: .5px; }}
.brand span {{ color: #f2b45c; }}
.head small {{ color: #cfe0f2; display: block; margin-top: 4px; }}
.meta {{ text-align: right; font-size: 13px; line-height: 1.7; }}
.meta b {{ font-size: 15px; }}
.body {{ padding: 28px 40px 40px; }}
.parties {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 20px; }}
.party {{ background: #f6f9fc; border-radius: 12px; padding: 14px 16px; font-size: 14px; }}
.party h3 {{ margin: 0 0 6px; font-size: 12px; text-transform: uppercase; letter-spacing: .08em; color: #5c6b80; }}
.kpis {{ display: grid; grid-template-columns: repeat(4,1fr); gap: 10px; margin-bottom: 22px; }}
.kpi {{ border: 1px solid #e3eaf3; border-radius: 12px; padding: 12px; }}
.kpi span {{ display: block; font-size: 12px; color: #5c6b80; }}
.kpi b {{ font-size: 20px; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ text-align: left; padding: 11px 12px; border-bottom: 1px solid #e8eef5; font-size: 14px; vertical-align: top; }}
th {{ background: #0f2744; color: white; font-size: 12px; letter-spacing: .04em; }}
td.num, th.num {{ text-align: right; white-space: nowrap; }}
small {{ color: #6a7890; }}
tfoot td {{ font-weight: 700; border-top: 2px solid #0f2744; }}
.assumption {{ margin-top: 18px; font-size: 13px; background: #fff6e9; border-left: 4px solid #f2b45c; border-radius: 8px; padding: 12px 16px; }}
.note {{ margin-top: 18px; font-size: 12px; color: #5c6b80; }}
</style>
</head>
<body>
<div class="sheet">
<div class="head">
<div>
<div class="brand">Open<span>Audit</span></div>
<small>Priorisation des audits énergétiques · Dislog / DMD</small>
</div>
<div class="meta">
<b>Devis {cell(payload['reference'])}</b><br>
Émis le {cell(payload['issued_on'])}<br>
Périmètre : {cell(payload['scope'])}
</div>
</div>
<div class="body">
<div class="parties">
<div class="party"><h3>Prestataire</h3>{cell(payload['provider'])}<br><small>Assistant d'audit local</small></div>
<div class="party"><h3>Client</h3>{cell(payload['client'])}<br><small>Responsable d'audit énergétique</small></div>
</div>
<div class="kpis">
<div class="kpi"><span>Shifts analysés</span><b>{payload['shifts_total']}</b></div>
<div class="kpi"><span>Score moyen</span><b>{payload['mean_score']:.3f}</b></div>
<div class="kpi"><span>Part à risque</span><b>{payload['high_risk_share']:.1%}</b></div>
<div class="kpi"><span>Audits proposés</span><b>{payload['capacity']}</b></div>
</div>
<table>
<thead>
<tr><th>#</th><th>Shift prioritaire</th><th>Prestation</th><th class="num">Durée</th><th class="num">Montant</th></tr>
</thead>
<tbody>
{"".join(rows)}
</tbody>
<tfoot>
<tr><td colspan="3">Total</td><td class="num">{payload['total_hours']:.1f} h</td><td class="num">{money(payload['total_amount'])}</td></tr>
</tfoot>
</table>
<div class="assumption">
Hypothèses de chiffrage : {payload['hours_per_audit']:.1f} h par audit, {money(payload['hourly_rate'])}/h.
Ces paramètres sont saisis par l'utilisateur, pas calculés par le modèle.
</div>
<p class="note">Données synthétiques : les résultats ne mesurent pas une performance réelle.
Le score est une priorité d'audit, pas un arrêt de ligne. Décision finale : responsable d'audit.</p>
</div>
</div>
</body>
</html>
"""

"""Deterministic audit tools. Every number returned here is computed in Python."""

from __future__ import annotations

import html
import re
from datetime import datetime
from pathlib import Path

import pandas as pd

from agent.audit_pdf import SCORE_MODEL, model_comparison, write_devis_pdf
from agent.data import NUMERIC, SEGMENTS, get_frame, project_root
from agent.explain import contributions, load_params

ACTIONS = {
    "consumption_gap_pct": "verify the energy baseline and metering for this line",
    "idle_time_pct": "check shutdown / standby procedures, reduce idle time",
    "load_variability_pct": "check load scheduling and process stability",
}
TOOL_NAMES = (
    "top_k",
    "explain_row",
    "segment_summary",
    "compare_segments",
    "compare_days",
    "daily_audit_plan",
    "audit_dashboard",
    "audit_devis_pdf",
)


def _as_float(value: object) -> float:
    return float(value)


def _row_payload(row: pd.Series) -> dict:
    return {
        "sample_id": str(row["sample_id"]),
        "observation_date": str(row["observation_date"]),
        "segment": str(row["segment"]),
        "score": _as_float(row["score"]),
        "rank": int(row["rank"]),
        "prediction": str(row["prediction"]),
        "consumption_gap_pct": _as_float(row["consumption_gap_pct"]),
        "idle_time_pct": _as_float(row["idle_time_pct"]),
        "load_variability_pct": _as_float(row["load_variability_pct"]),
    }


def _frame(data: pd.DataFrame | None) -> pd.DataFrame:
    return get_frame() if data is None else data


def _parse_date(value: str | None) -> tuple[str | None, dict | None]:
    if value is None or value == "":
        return None, None
    text = str(value).strip()
    if text.lower() in {"null", "none"}:
        return None, None
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return None, {"error": f"Invalid date: {text}. Expected YYYY-MM-DD."}
    try:
        datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        return None, {"error": f"Invalid date: {text}. Expected YYYY-MM-DD."}
    return text, None


def _parse_segment(value: str | None) -> tuple[str | None, dict | None]:
    if value is None or value == "":
        return None, None
    text = str(value)
    if text not in SEGMENTS:
        return None, {"error": f"Unknown segment: {text}. Expected ligne_A, ligne_B, or ligne_C."}
    return text, None


def _positive_int(value: object, name: str) -> tuple[int | None, dict | None]:
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None, {"error": f"{name} must be a positive integer."}
    if number < 1:
        return None, {"error": f"{name} must be a positive integer."}
    return number, None


def _filter_date(frame: pd.DataFrame, date: str | None) -> tuple[pd.DataFrame | None, dict | None]:
    if date is None:
        return frame, None
    selected = frame[frame["observation_date"] == date]
    if selected.empty:
        return None, {"error": f"No rows for date {date}."}
    return selected, None


def _mean(series: pd.Series) -> float:
    return float(series.mean())


def _high_risk_share(frame: pd.DataFrame) -> float:
    if frame.empty:
        return 0.0
    return float((frame["prediction"] == "yes").mean())


def _params_or_error(params: dict | None) -> tuple[dict | None, dict | None]:
    if params is not None:
        return params, None
    try:
        return load_params(), None
    except FileNotFoundError as exc:
        return None, {"error": str(exc)}


def _numeric_driver(row: dict, params: dict) -> dict:
    numeric = [item for item in contributions(row, params) if item["feature"] in ACTIONS]
    return max(numeric, key=lambda item: item["contribution"])


def top_k(
    date: str | None = None,
    k: int = 5,
    segment: str | None = None,
    data: pd.DataFrame | None = None,
) -> dict:
    """Highest scores for one day or for the whole evaluation window."""
    parsed_date, date_error = _parse_date(date)
    if date_error:
        return date_error
    parsed_segment, segment_error = _parse_segment(segment)
    if segment_error:
        return segment_error
    limit, limit_error = _positive_int(k, "k")
    if limit_error or limit is None:
        return limit_error or {"error": "k must be a positive integer."}
    selected, empty = _filter_date(_frame(data), parsed_date)
    if empty or selected is None:
        return empty or {"error": "No rows."}
    if parsed_segment is not None:
        selected = selected[selected["segment"] == parsed_segment]
        if selected.empty:
            scope = parsed_date or "the evaluation window"
            return {"error": f"No rows for segment {parsed_segment} on {scope}."}
    ordered = selected.sort_values(["score", "sample_id"], ascending=[False, True]).head(limit)
    return {
        "date": parsed_date,
        "k": limit,
        "segment": parsed_segment,
        "rows": [_row_payload(row) for _, row in ordered.iterrows()],
    }


def explain_row(
    sample_id: str,
    data: pd.DataFrame | None = None,
    params: dict | None = None,
) -> dict:
    """Top 3 score drivers for one sample_id. Score and rank come from the submission file."""
    if not sample_id:
        return {"error": "sample_id is required."}
    frame = _frame(data)
    matched = frame[frame["sample_id"] == str(sample_id)]
    if matched.empty:
        return {"error": f"Unknown sample_id: {sample_id}"}
    model_params, params_error = _params_or_error(params)
    if params_error or model_params is None:
        return params_error or {"error": "Logistic parameters are missing."}
    row = matched.iloc[0]
    payload = _row_payload(row)
    drivers = contributions(payload, model_params)[:3]
    for driver in drivers:
        driver["contribution"] = round(float(driver["contribution"]), 6)
    payload["drivers"] = drivers
    return payload


def segment_summary(
    segment: str,
    date: str | None = None,
    data: pd.DataFrame | None = None,
) -> dict:
    """Count, mean score, high-risk share, and mean signals for one line."""
    parsed_segment, segment_error = _parse_segment(segment)
    if segment_error or parsed_segment is None:
        return segment_error or {"error": "segment is required."}
    parsed_date, date_error = _parse_date(date)
    if date_error:
        return date_error
    selected, empty = _filter_date(_frame(data), parsed_date)
    if empty or selected is None:
        return empty or {"error": "No rows."}
    selected = selected[selected["segment"] == parsed_segment]
    if selected.empty:
        scope = parsed_date or "the evaluation window"
        return {"error": f"No rows for segment {parsed_segment} on {scope}."}
    summary = {
        "segment": parsed_segment,
        "date": parsed_date,
        "count": int(len(selected)),
        "mean_score": _mean(selected["score"]),
        "high_risk_share": _high_risk_share(selected),
    }
    for column in NUMERIC:
        summary[f"mean_{column}"] = _mean(selected[column])
    return summary


def compare_segments(date: str | None = None, data: pd.DataFrame | None = None) -> dict:
    """Rank ligne_A, ligne_B, and ligne_C by mean score."""
    parsed_date, date_error = _parse_date(date)
    if date_error:
        return date_error
    selected, empty = _filter_date(_frame(data), parsed_date)
    if empty or selected is None:
        return empty or {"error": "No rows."}
    rows = []
    for segment in SEGMENTS:
        part = selected[selected["segment"] == segment]
        if part.empty:
            continue
        rows.append(
            {
                "segment": segment,
                "count": int(len(part)),
                "mean_score": _mean(part["score"]),
                "high_risk_share": _high_risk_share(part),
            }
        )
    rows.sort(key=lambda item: (-item["mean_score"], item["segment"]))
    return {"date": parsed_date, "segments": rows}


def compare_days(date_a: str, date_b: str, data: pd.DataFrame | None = None) -> dict:
    """Change in mean score and high-risk share between two days."""
    for label, value in (("date_a", date_a), ("date_b", date_b)):
        parsed, error = _parse_date(value)
        if error or parsed is None:
            return error or {"error": f"{label} is required."}
    frame = _frame(data)
    parts = {}
    for key, value in (("date_a", str(date_a)), ("date_b", str(date_b))):
        selected, empty = _filter_date(frame, value)
        if empty or selected is None:
            return empty or {"error": f"No rows for date {value}."}
        parts[key] = selected
    mean_a = _mean(parts["date_a"]["score"])
    mean_b = _mean(parts["date_b"]["score"])
    share_a = _high_risk_share(parts["date_a"])
    share_b = _high_risk_share(parts["date_b"])
    return {
        "date_a": str(date_a),
        "date_b": str(date_b),
        "count_a": int(len(parts["date_a"])),
        "count_b": int(len(parts["date_b"])),
        "mean_score_a": mean_a,
        "mean_score_b": mean_b,
        "mean_score_change": mean_b - mean_a,
        "high_risk_share_a": share_a,
        "high_risk_share_b": share_b,
        "high_risk_share_change": share_b - share_a,
    }


def daily_audit_plan(
    date: str,
    capacity: int = 3,
    data: pd.DataFrame | None = None,
    params: dict | None = None,
) -> dict:
    """Top rows to audit on one day, with one action taken from the strongest numeric driver."""
    parsed_date, date_error = _parse_date(date)
    if date_error or parsed_date is None:
        return date_error or {"error": "date is required."}
    limit, limit_error = _positive_int(capacity, "capacity")
    if limit_error or limit is None:
        return limit_error or {"error": "capacity must be a positive integer."}
    model_params, params_error = _params_or_error(params)
    if params_error or model_params is None:
        return params_error or {"error": "Logistic parameters are missing."}
    selected, empty = _filter_date(_frame(data), parsed_date)
    if empty or selected is None:
        return empty or {"error": "No rows."}
    ordered = selected.sort_values(["score", "sample_id"], ascending=[False, True]).head(limit)
    rows = []
    by_segment: dict[str, list[str]] = {}
    for _, row in ordered.iterrows():
        payload = _row_payload(row)
        driver = _numeric_driver(payload, model_params)
        payload["top_driver"] = driver["feature"]
        payload["top_driver_contribution"] = round(float(driver["contribution"]), 6)
        payload["action"] = ACTIONS[driver["feature"]]
        rows.append(payload)
        by_segment.setdefault(payload["segment"], []).append(payload["sample_id"])
    return {
        "date": parsed_date,
        "capacity": limit,
        "rows": rows,
        "by_segment": by_segment,
    }


def _render_report(payload: dict) -> str:
    """Self-contained HTML brief. Every figure is already in payload."""
    def cell(value: object) -> str:
        return html.escape(str(value))

    def pct(value: float) -> str:
        return f"{value:.1%}"

    segment_rows = []
    max_score = max((item["mean_score"] for item in payload["segments"]), default=1.0) or 1.0
    for item in payload["segments"]:
        width = max(4, round(100 * item["mean_score"] / max_score))
        segment_rows.append(
            "<tr>"
            f"<td>{cell(item['segment'])}</td>"
            f"<td>{item['count']}</td>"
            f"<td>{item['mean_score']:.3f}</td>"
            f"<td>{pct(item['high_risk_share'])}</td>"
            f"<td><span class=\"bar\" style=\"width:{width}%\"></span></td>"
            "</tr>"
        )
    audit_cards = []
    for row in payload["top_rows"]:
        audit_cards.append(
            "<article class=\"card\">"
            f"<header><strong>{cell(row['sample_id'])}</strong> · {cell(row['segment'])} · rang {row['rank']}</header>"
            f"<p>Score {row['score']:.3f} · écart {row['consumption_gap_pct']:.1f}% · "
            f"arrêt {row['idle_time_pct']:.1f}% · variabilité {row['load_variability_pct']:.1f}%</p>"
            f"<p class=\"action\">{cell(row.get('action', ''))}</p>"
            "</article>"
        )
    from agent.charts import html_images, images_for_report

    scope = payload["date"] or "fenêtre d'évaluation"
    charts = html_images(images_for_report(payload))
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8"/>
<title>Note d'audit énergétique — {cell(scope)}</title>
<style>
:root {{ color-scheme: light; }}
body {{ margin: 0; font-family: "Segoe UI", sans-serif; background: #eef3f8; color: #142033; }}
header.banner {{ background: #0f2744; color: white; padding: 28px 40px; }}
header.banner p {{ margin: 6px 0 0; color: #d5e2f2; }}
main {{ max-width: 1080px; margin: 0 auto; padding: 24px; }}
.kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }}
.kpi {{ background: white; border-radius: 12px; padding: 16px; box-shadow: 0 1px 2px rgba(15,39,68,.08); }}
.kpi span {{ display: block; color: #5c6b80; font-size: 13px; }}
.kpi strong {{ font-size: 28px; }}
section {{ margin-top: 22px; }}
h2 {{ font-size: 18px; }}
table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 12px; overflow: hidden; }}
th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid #e6edf5; font-size: 14px; }}
th {{ background: #f7fafc; }}
.bar {{ display: block; height: 10px; background: #1f4e79; border-radius: 99px; }}
.cards {{ display: grid; gap: 12px; }}
.card {{ background: white; border-left: 4px solid #c47b2b; border-radius: 10px; padding: 12px 16px; }}
.action {{ color: #0f2744; font-weight: 600; }}
figure {{ background: white; border-radius: 12px; padding: 12px; margin-top: 16px; }}
img {{ max-width: 100%; height: auto; }}
footer {{ color: #5c6b80; font-size: 13px; margin-top: 28px; }}
</style>
</head>
<body>
<header class="banner">
<h1>Note d'audit énergétique</h1>
<p>Dislog / DMD · {cell(scope)} · priorisation, pas un arrêt de ligne</p>
</header>
<main>
<div class="kpis">
<div class="kpi"><span>Shifts</span><strong>{payload["count"]}</strong></div>
<div class="kpi"><span>Score moyen</span><strong>{payload["mean_score"]:.3f}</strong></div>
<div class="kpi"><span>Part à risque</span><strong>{pct(payload["high_risk_share"])}</strong></div>
<div class="kpi"><span>Capacité du jour</span><strong>{payload["capacity"]}</strong></div>
</div>
<section>
<h2>Lignes, du score moyen le plus haut au plus bas</h2>
<table>
<thead><tr><th>Ligne</th><th>Effectif</th><th>Score moyen</th><th>Part yes</th><th></th></tr></thead>
<tbody>
{"".join(segment_rows)}
</tbody>
</table>
</section>
<section>
<h2>Shifts à vérifier en premier</h2>
<div class="cards">
{"".join(audit_cards)}
</div>
</section>
<section>
<h2>Diagramme et graphiques</h2>
{charts}
</section>
<footer>Données synthétiques : les résultats ne mesurent pas une performance réelle. Décision finale : responsable d'audit.</footer>
</main>
</body>
</html>
"""


def audit_dashboard(
    date: str | None = None,
    capacity: int = 3,
    data: pd.DataFrame | None = None,
    params: dict | None = None,
    output_dir: Path | None = None,
) -> dict:
    """Write an HTML brief from the other tools and return the same figures."""
    parsed_date, date_error = _parse_date(date)
    if date_error:
        return date_error
    limit, limit_error = _positive_int(capacity, "capacity")
    if limit_error or limit is None:
        return limit_error or {"error": "capacity must be a positive integer."}
    frame = _frame(data)
    selected, empty = _filter_date(frame, parsed_date)
    if empty or selected is None:
        return empty or {"error": "No rows."}
    segments = compare_segments(parsed_date, data=frame)
    if "error" in segments:
        return segments
    if parsed_date is None:
        ranked = top_k(k=limit, data=frame)
        plan_rows = ranked.get("rows", [])
        for row in plan_rows:
            model_params, params_error = _params_or_error(params)
            if params_error or model_params is None:
                return params_error or {"error": "Logistic parameters are missing."}
            driver = _numeric_driver(row, model_params)
            row["action"] = ACTIONS[driver["feature"]]
    else:
        plan = daily_audit_plan(parsed_date, capacity=limit, data=frame, params=params)
        if "error" in plan:
            return plan
        plan_rows = plan["rows"]
    payload = {
        "date": parsed_date,
        "capacity": limit,
        "count": int(len(selected)),
        "mean_score": _mean(selected["score"]),
        "high_risk_share": _high_risk_share(selected),
        "segments": segments["segments"],
        "top_rows": plan_rows,
    }
    destination = output_dir or (project_root() / "reports")
    destination.mkdir(parents=True, exist_ok=True)
    stamp = parsed_date or "all"
    report_file = destination / f"audit_dashboard_{stamp}.html"
    report_file.write_text(_render_report(payload), encoding="utf-8")
    try:
        relative = str(report_file.relative_to(project_root())).replace("\\", "/")
    except ValueError:
        relative = str(report_file)
    payload["report_path"] = relative
    return payload


def _audit_choice(value: object, prediction: str) -> tuple[str, str]:
    """User flag wins. Otherwise the stored prediction is the audit flag."""
    if value is None:
        return ("oui" if str(prediction).lower() == "yes" else "non"), "submission"
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"oui", "yes", "true", "audit", "1"}:
            return "oui", "demande"
        if lowered in {"non", "no", "false", "pas", "0"}:
            return "non", "demande"
        return ("oui" if str(prediction).lower() == "yes" else "non"), "submission"
    return ("oui" if value else "non"), "demande"


def _devis_row(row: pd.Series, audit: str, source: str) -> dict:
    return {
        "sample_id": str(row["sample_id"]),
        "model": SCORE_MODEL,
        "segment": str(row["segment"]),
        "observation_date": str(row["observation_date"]),
        "score": _as_float(row["score"]),
        "rank": int(row["rank"]),
        "prediction": str(row["prediction"]),
        "audit": audit,
        "audit_source": source,
    }


def audit_devis_pdf(
    date: str | None = None,
    segment: str | None = None,
    decisions: list | None = None,
    data: pd.DataFrame | None = None,
    output_dir: Path | None = None,
) -> dict:
    """PDF quote: model, line, time, and whether each named shift needs an audit."""
    frame = _frame(data)
    parsed_date, date_error = _parse_date(date)
    if date_error:
        return date_error
    parsed_segment, segment_error = _parse_segment(segment)
    if segment_error:
        return segment_error
    chosen: list[dict] = []
    if decisions:
        for item in decisions:
            if not isinstance(item, dict) or not item.get("sample_id"):
                return {"error": "Each decision needs a sample_id."}
            sample_id = str(item["sample_id"])
            found = frame[frame["sample_id"] == sample_id]
            if found.empty:
                return {"error": f"Unknown sample_id: {sample_id}"}
            audit, source = _audit_choice(item.get("audit"), str(found.iloc[0]["prediction"]))
            chosen.append(_devis_row(found.iloc[0], audit, source))
    else:
        selected = frame
        if parsed_date is not None:
            selected = selected[selected["observation_date"] == parsed_date]
        if parsed_segment is not None:
            selected = selected[selected["segment"] == parsed_segment]
        if selected.empty:
            return {"error": "No shifts match this devis."}
        for _, row in selected.sort_values("rank").iterrows():
            audit, source = _audit_choice(None, str(row["prediction"]))
            chosen.append(_devis_row(row, audit, source))
    audit_yes = sum(1 for row in chosen if row["audit"] == "oui")
    payload = {
        "score_model": SCORE_MODEL,
        "models": model_comparison(project_root()),
        "date": parsed_date,
        "segment": parsed_segment,
        "count": len(chosen),
        "audit_yes": audit_yes,
        "audit_no": len(chosen) - audit_yes,
        "rows": chosen,
    }
    destination = output_dir or (project_root() / "reports")
    destination.mkdir(parents=True, exist_ok=True)
    stamp = parsed_date or parsed_segment or "all"
    pdf_file = destination / f"devis_audit_{stamp}.pdf"
    write_devis_pdf(payload, pdf_file)
    try:
        relative = str(pdf_file.relative_to(project_root())).replace("\\", "/")
    except ValueError:
        relative = str(pdf_file)
    payload["pdf_path"] = relative
    return payload


def execute(tool: str, args: dict | None = None, data: pd.DataFrame | None = None, params: dict | None = None) -> dict:
    """Run one tool. Unknown names return an error dict."""
    args = dict(args or {})
    if tool == "top_k":
        return top_k(date=args.get("date"), k=args.get("k", 5), segment=args.get("segment"), data=data)
    if tool == "explain_row":
        return explain_row(str(args.get("sample_id", "")), data=data, params=params)
    if tool == "segment_summary":
        return segment_summary(str(args.get("segment", "")), date=args.get("date"), data=data)
    if tool == "compare_segments":
        return compare_segments(date=args.get("date"), data=data)
    if tool == "compare_days":
        return compare_days(str(args.get("date_a", "")), str(args.get("date_b", "")), data=data)
    if tool == "daily_audit_plan":
        return daily_audit_plan(str(args.get("date", "")), capacity=args.get("capacity", 3), data=data, params=params)
    if tool == "audit_dashboard":
        output = args.get("output_dir")
        return audit_dashboard(
            date=args.get("date"),
            capacity=args.get("capacity", 3),
            data=data,
            params=params,
            output_dir=Path(output) if output else None,
        )
    if tool == "audit_devis_pdf":
        output = args.get("output_dir")
        return audit_devis_pdf(
            date=args.get("date"),
            segment=args.get("segment"),
            decisions=args.get("decisions"),
            data=data,
            output_dir=Path(output) if output else None,
        )
    return {"error": f"Unknown tool: {tool}"}

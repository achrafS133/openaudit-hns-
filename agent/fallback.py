"""Template answers. Every number is copied from the tool result."""

from __future__ import annotations

import re

RECOMMEND_FR = "Il est recommandé de vérifier"
RECOMMEND_EN = "It is recommended to check"
RECOMMEND_AR = "يُنصح بالتحقق"


def language_of(question: str) -> str:
    """fr, en, or ar. Arabic script wins, then French markers."""
    if re.search(r"[\u0600-\u06FF]", question):
        return "ar"
    lowered = question.lower()
    if re.search(r"[àâçéèêëîïôùûü]", question, re.I) or any(
        word in lowered for word in ("quelles", "pourquoi", "est-elle", "auditer", "pire", "moyenne")
    ):
        return "fr"
    return "en"


def _score(value: float) -> str:
    return f"{float(value):.2f}"


def _pct(value: float) -> str:
    return f"{float(value):.1f}%"


def _feature(value: float) -> str:
    return f"{float(value):.1f}"


def _lines(rows: list[dict]) -> list[str]:
    rendered = []
    for row in rows:
        rendered.append(
            f"{row['sample_id']} | {row['segment']} | score {_score(row['score'])} | "
            f"rank {int(row['rank'])} | gap {_feature(row['consumption_gap_pct'])}% | "
            f"idle {_feature(row['idle_time_pct'])}% | variability {_feature(row['load_variability_pct'])}%"
        )
    return rendered


def fallback_answer(question: str, tool: str, result: dict) -> str:
    """Short business answer in the question language, using only result fields."""
    lang = language_of(question)
    if "error" in result:
        if lang == "fr":
            return f"Je n'ai pas cette information. {result['error']}"
        if lang == "ar":
            return f"ليست لدي هذه المعلومة. {result['error']}"
        return f"I don't have this information. {result['error']}"
    recommend = {"fr": RECOMMEND_FR, "en": RECOMMEND_EN, "ar": RECOMMEND_AR}[lang]
    if tool == "top_k":
        header = {
            "fr": f"Priorité sur {result['rows'].__len__()} shift(s).",
            "en": f"Priority on {len(result['rows'])} shift(s).",
            "ar": f"الأولوية لـ {len(result['rows'])} ورديات.",
        }[lang]
        return "\n".join([header, *_lines(result["rows"]), f"{recommend}."])
    if tool == "explain_row":
        bits = []
        for driver in result["drivers"]:
            if driver["feature"] == "segment":
                bits.append(f"segment {driver['segment']} {driver['direction']} ({_score(driver['contribution'])})")
            else:
                bits.append(
                    f"{driver['feature']} {_feature(driver['raw_pct'])}% {driver['direction']} "
                    f"({_score(driver['contribution'])})"
                )
        ident = result["sample_id"]
        score = _score(result["score"])
        rank = int(result["rank"])
        if lang == "fr":
            return (
                f"{ident} a le score {score} et le rang {rank}.\n"
                + "\n".join(bits)
                + f"\n{recommend} le signal le plus fort avant d'auditer."
            )
        if lang == "ar":
            return (
                f"{ident} النتيجة {score} والترتيب {rank}.\n"
                + "\n".join(bits)
                + f"\n{recommend} أقوى إشارة قبل التدقيق."
            )
        return (
            f"{ident} has score {score} and rank {rank}.\n"
            + "\n".join(bits)
            + f"\n{recommend} the strongest signal before the audit."
        )
    if tool == "segment_summary":
        text = (
            f"{result['segment']}: count {int(result['count'])}, "
            f"mean score {_score(result['mean_score'])}, "
            f"high-risk share {_pct(100 * result['high_risk_share'])}, "
            f"mean gap {_feature(result['mean_consumption_gap_pct'])}%, "
            f"mean idle {_feature(result['mean_idle_time_pct'])}%, "
            f"mean variability {_feature(result['mean_load_variability_pct'])}%."
        )
        return f"{text}\n{recommend}."
    if tool == "compare_segments":
        lines = [
            f"{item['segment']}: mean score {_score(item['mean_score'])}, "
            f"high-risk share {_pct(100 * item['high_risk_share'])}, count {int(item['count'])}"
            for item in result["segments"]
        ]
        return "\n".join([*lines, f"{recommend}."])
    if tool == "compare_days":
        return (
            f"{result['date_a']} mean score {_score(result['mean_score_a'])}, "
            f"high-risk share {_pct(100 * result['high_risk_share_a'])}.\n"
            f"{result['date_b']} mean score {_score(result['mean_score_b'])}, "
            f"high-risk share {_pct(100 * result['high_risk_share_b'])}.\n"
            f"Change in mean score {_score(result['mean_score_change'])}. "
            f"Change in high-risk share {_pct(100 * result['high_risk_share_change'])}.\n"
            f"{recommend}."
        )
    if tool == "daily_audit_plan":
        lines = []
        for row in result["rows"]:
            lines.append(
                f"{row['sample_id']} | {row['segment']} | score {_score(row['score'])} | "
                f"rank {int(row['rank'])} | {row['action']}"
            )
        title = {
            "fr": f"Plan du {result['date']} pour {int(result['capacity'])} audit(s).",
            "en": f"Plan for {result['date']}, capacity {int(result['capacity'])}.",
            "ar": f"خطة {result['date']} لسعة {int(result['capacity'])}.",
        }[lang]
        return "\n".join([title, *lines, f"{recommend}."])
    if tool == "audit_devis_pdf":
        if lang == "fr":
            return (
                f"Devis PDF : {result['pdf_path']}.\n"
                f"Modèle {result['score_model']}. {int(result['count'])} ligne(s). "
                f"Audit oui : {int(result['audit_yes'])}. Audit non : {int(result['audit_no'])}.\n"
                f"{recommend}."
            )
        if lang == "ar":
            return (
                f"PDF: {result['pdf_path']}.\n"
                f"{result['score_model']}. {int(result['count'])} سطر. "
                f"تدقيق نعم: {int(result['audit_yes'])}. لا: {int(result['audit_no'])}.\n"
                f"{recommend}."
            )
        return (
            f"Quote PDF: {result['pdf_path']}.\n"
            f"Model {result['score_model']}. {int(result['count'])} line(s). "
            f"Audit yes: {int(result['audit_yes'])}. Audit no: {int(result['audit_no'])}.\n"
            f"{recommend}."
        )
    if tool == "audit_dashboard":
        return (
            f"Report {result['report_path']}.\n"
            f"count {int(result['count'])}, mean score {_score(result['mean_score'])}, "
            f"high-risk share {_pct(100 * result['high_risk_share'])}, "
            f"capacity {int(result['capacity'])}.\n"
            f"{recommend}."
        )
    return f"{recommend}."

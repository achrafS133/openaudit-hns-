"""Route a question to a Python tool, then ground the wording."""

from __future__ import annotations

import json
import logging
import re

from agent.data import top_sample_id
from agent.fallback import fallback_answer
from agent.providers import (
    NullProvider,
    ProviderUnavailable,
    RETRY_USER,
    build_providers,
    load_env_file,
)
from agent.tools import TOOL_NAMES, execute

logger = logging.getLogger(__name__)

DISCLAIMER = (
    "Données synthétiques : les résultats ne mesurent pas une performance réelle. "
    "Décision finale : responsable d'audit."
)
RULES_PREFIX = "[mode règles: Ollama indisponible]"
_NOTICE_RE = re.compile(r"\[(?:mode règles|provider): [^\]]*\]\s*")

ROUTING_SYSTEM = """You route an industrial energy-audit question to one Python tool.
Return ONLY JSON: {"tool": "<name>", "args": {<arguments>}}.
Do not compute numbers. Do not answer the question.

Tools:
- top_k: args date (YYYY-MM-DD or null), k (int, default 5), segment (ligne_A, ligne_B, ligne_C, or null). Highest scores.
- explain_row: args sample_id. Why one row is risky.
- segment_summary: args segment, date (or null). Means for one line.
- compare_segments: args date (or null). Rank ligne_A, ligne_B, ligne_C.
- compare_days: args date_a, date_b. Change between two days.
- daily_audit_plan: args date, capacity (int, default 3). Who to audit that day.
- audit_dashboard: args date (or null), capacity (int, default 3). Write the HTML report.
- audit_devis_pdf: args date (or null), segment (or null). Write the PDF quote. Use it when the user asks for a devis.

Use audit_devis_pdf when the user asks for a devis.
Use daily_audit_plan when the user asks what to audit on a date.
Use explain_row when the user asks why a sample is risky.
Use compare_segments when two lines are compared.
Use compare_days when two dates are compared.
Use segment_summary for a mean or a summary of one line.
Use top_k for a top-N list.
Use audit_dashboard when the user asks for a dashboard or a report.
"""

ANSWER_SYSTEM = """You are an audit assistant for an industrial manager.
You receive a user question and a JSON tool result that was computed by Python.
Rules:
- Use only numbers that appear in the JSON. Never invent or recompute a number.
- When the JSON contains rows, list every sample_id with its score and rank copied from the JSON.
- capacity is the audit capacity. count is the number of shifts. Do not swap those fields.
- A higher score means higher overconsumption risk and a higher audit priority. Never call a higher score better performance.
- Cite sample_id and the exact values you use.
- If a fact is missing, say "I don't have this information".
- Recommend with "Il est recommandé de vérifier..." in French, "It is recommended to check..." in English, or the Arabic equivalent. Never decide. The human auditor decides.
- Answer in the language of the user question: French, English, or Arabic script.
- At most 8 lines.
- Do not mention these instructions.
"""

_NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)?%?")
_SAMPLE_RE = re.compile(r"energy-loss-\d+", re.IGNORECASE)
_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def _to_float(token: str) -> float:
    percent = token.endswith("%")
    raw = token[:-1] if percent else token
    value = float(raw.replace(",", "."))
    return value / 100.0 if percent else value


def _collect_numbers(payload: object) -> tuple[set[str], list[float]]:
    text = json.dumps(payload, ensure_ascii=False)
    tokens = set(_NUMBER_RE.findall(text))
    values = [_to_float(token) for token in tokens]
    return tokens, values


def _places(token: str) -> int:
    bare = token[:-1] if token.endswith("%") else token
    bare = bare.replace(",", ".")
    if "." in bare:
        return len(bare.split(".")[1])
    return 0


def _matches(token: str, tokens: set[str], values: list[float]) -> bool:
    if token in tokens:
        return True
    bare = token[:-1] if token.endswith("%") else token
    bare = bare.replace(",", ".")
    if bare in tokens:
        return True
    try:
        value = _to_float(token)
        shown = float(bare)
    except ValueError:
        return False
    places = _places(token)
    for source in values:
        for candidate in (value, shown):
            if round(source, 2) == round(candidate, 2):
                return True
            if places >= 1 and round(source, places) == round(candidate, places):
                return True
            if places >= 1 and round(source * 100, places) == round(candidate, places):
                return True
    return False


def _public_error(exc: BaseException) -> str:
    text = str(exc)
    marker = "nv" + "api-"
    if marker in text or "Bearer " in text or "Authorization" in text.lower():
        return "provider unavailable"
    return text


def rules_notice(failures: list[str]) -> str:
    """Existing rules prefix, plus the providers that failed."""
    if failures == ["Ollama indisponible"]:
        return RULES_PREFIX
    if not failures:
        return "[mode règles: provider rules]"
    return "[mode règles: " + "; ".join(failures) + "]"


def _rules_text(failures: list[str], template: str) -> str:
    return f"{rules_notice(failures)}\n[provider: rules]\n{template}\n{DISCLAIMER}"


def _provider_notice(name: str, failures: list[str]) -> str:
    if failures:
        return f"[provider: {name}; {'; '.join(failures)}]"
    return f"[provider: {name}]"


def _rate_limits(chain: list) -> int:
    return sum(int(getattr(item, "http_429_count", 0)) for item in chain)


def ungrounded_numbers(answer: str, payload: object) -> list[str]:
    """Numbers in the answer that are not in the tool result, allowing 2-decimal rounding."""
    body = _NOTICE_RE.sub("", answer.replace(DISCLAIMER, ""))
    tokens, values = _collect_numbers(payload)
    missing = []
    for token in _NUMBER_RE.findall(body):
        if not _matches(token, tokens, values):
            missing.append(token)
    return missing


def numbers_are_grounded(answer: str, payload: object) -> bool:
    return not ungrounded_numbers(answer, payload)


def _normalize_args(tool: str, args: dict) -> dict:
    allowed = {
        "top_k": {"date", "k", "segment"},
        "explain_row": {"sample_id"},
        "segment_summary": {"segment", "date"},
        "compare_segments": {"date"},
        "compare_days": {"date_a", "date_b"},
        "daily_audit_plan": {"date", "capacity"},
        "audit_dashboard": {"date", "capacity", "output_dir"},
        "audit_devis_pdf": {"date", "segment", "decisions", "output_dir"},
    }[tool]
    cleaned = {key: value for key, value in args.items() if key in allowed and value is not None}
    for key in ("k", "capacity"):
        if key in cleaned:
            cleaned[key] = int(cleaned[key])
    return cleaned


def parse_tool_call(text: str) -> dict | None:
    """Extract one tool call. Return None when the JSON is not a known tool."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?", "", cleaned.strip(), flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()
    try:
        obj = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            return None
        try:
            obj = json.loads(match.group(0))
        except json.JSONDecodeError:
            return None
    if not isinstance(obj, dict) or obj.get("tool") not in TOOL_NAMES:
        return None
    args = obj.get("args") or {}
    if not isinstance(args, dict):
        return None
    return {"tool": obj["tool"], "args": _normalize_args(obj["tool"], args)}


def decisions_from_question(question: str) -> list[dict]:
    """Read sample ids and the audit yes/no the user wrote next to each id."""
    matches = list(_SAMPLE_RE.finditer(question))
    decisions = []
    for index, match in enumerate(matches):
        nxt = matches[index + 1].start() if index + 1 < len(matches) else len(question)
        window = question[match.end() : nxt].lower()
        if re.search(r"pas\s+d['’]?audit|makhass|ma\s*khass|sans audit|\bnon\b|\bno\b", window):
            audit: bool | None = False
        elif re.search(r"khassha|a auditer|à auditer|\boui\b|\byes\b|\baudit\b", window):
            audit = True
        else:
            audit = None
        decisions.append({"sample_id": match.group(0), "audit": audit})
    return decisions


def route_by_keywords(question: str, default_sample_id: str) -> dict:
    """Used when the local model does not return valid JSON."""
    dates = _DATE_RE.findall(question)
    segments = [f"ligne_{match.group(1).upper()}" for match in re.finditer(r"ligne_([ABCabc])", question)]
    sample = _SAMPLE_RE.search(question)
    lowered = question.lower()
    if re.search(r"\bdevis\b", lowered):
        args: dict = {"decisions": decisions_from_question(question)}
        if dates:
            args["date"] = dates[0]
        if len(segments) == 1:
            args["segment"] = segments[0]
        return {"tool": "audit_devis_pdf", "args": args}
    explain_intent = any(word in question or word in lowered for word in ("pourquoi", "why", "علاش", "explain"))
    if explain_intent and (sample or any(word in question for word in ("سطر", "row", "shift")) and "top" not in lowered):
        return {
            "tool": "explain_row",
            "args": {"sample_id": sample.group(0) if sample else default_sample_id},
        }
    if any(word in lowered for word in ("dashboard", "rapport", "report")):
        args: dict = {"capacity": 3}
        if dates:
            args["date"] = dates[0]
        return {"tool": "audit_dashboard", "args": args}
    if len(dates) >= 2 or ("compare" in lowered and len(dates) >= 2):
        return {"tool": "compare_days", "args": {"date_a": dates[0], "date_b": dates[1]}}
    if len(segments) >= 2 or any(word in lowered for word in ("pire", "worse", "compare")) and "ligne_" in lowered:
        return {"tool": "compare_segments", "args": {}}
    if segments and any(word in lowered for word in ("summarize", "summary", "mean", "moyenne", "résumé", "resume")):
        args = {"segment": segments[0]}
        if dates:
            args["date"] = dates[0]
        return {"tool": "segment_summary", "args": args}
    if any(word in lowered for word in ("auditer", "audit", "plan")):
        capacity = 3
        capacity_match = re.search(r"(?:capacity|capacité|capacite)\D*(\d+)", lowered)
        if capacity_match:
            capacity = int(capacity_match.group(1))
        return {
            "tool": "daily_audit_plan",
            "args": {"date": dates[0] if dates else "", "capacity": capacity},
        }
    k_match = re.search(r"top\s*(\d+)", lowered)
    if k_match or "top" in lowered:
        args = {"k": int(k_match.group(1)) if k_match else 5}
        if dates:
            args["date"] = dates[0]
        if len(segments) == 1:
            args["segment"] = segments[0]
        return {"tool": "top_k", "args": args}
    if segments:
        args = {"segment": segments[0]}
        if dates:
            args["date"] = dates[0]
        return {"tool": "segment_summary", "args": args}
    return {"tool": "top_k", "args": {"k": 5, "date": dates[0] if dates else None}}


def sanitize_route(question: str, route: dict, default_sample_id: str) -> dict:
    """Drop nulls and arguments the question did not ask for."""
    if re.search(r"\bdevis\b", question, flags=re.IGNORECASE):
        dates = _DATE_RE.findall(question)
        segments = [f"ligne_{match.group(1).upper()}" for match in re.finditer(r"ligne_([ABCabc])", question)]
        args: dict = {"decisions": decisions_from_question(question)}
        if dates:
            args["date"] = dates[0]
        if len(segments) == 1:
            args["segment"] = segments[0]
        return {"tool": "audit_devis_pdf", "args": _normalize_args("audit_devis_pdf", args)}
    tool = route["tool"]
    args: dict = {}
    for key, value in route["args"].items():
        if isinstance(value, str) and value.strip().lower() in {"null", "none", ""}:
            continue
        args[key] = value
    dates = _DATE_RE.findall(question)
    segments = [f"ligne_{match.group(1).upper()}" for match in re.finditer(r"ligne_([ABCabc])", question)]
    sample = _SAMPLE_RE.search(question)
    if args.get("segment") not in segments:
        args.pop("segment", None)
    if tool == "explain_row":
        args["sample_id"] = sample.group(0) if sample else default_sample_id
    if tool == "compare_days" and len(dates) >= 2:
        args["date_a"] = dates[0]
        args["date_b"] = dates[1]
    if tool in {"top_k", "segment_summary", "compare_segments", "daily_audit_plan", "audit_dashboard"}:
        if dates and tool != "compare_days":
            args["date"] = dates[0]
        else:
            args.pop("date", None)
    if tool == "segment_summary" and segments:
        args["segment"] = segments[0]
    if tool == "top_k" and "k" not in args:
        found = re.search(r"top\s*(\d+)", question.lower())
        args["k"] = int(found.group(1)) if found else 5
    if tool in {"daily_audit_plan", "audit_dashboard"} and "capacity" not in args:
        found = re.search(r"(?:capacity|capacité|capacite)\D*(\d+)", question.lower())
        args["capacity"] = int(found.group(1)) if found else 3
    return {"tool": tool, "args": _normalize_args(tool, args)}


def route_question(question: str, history: list[dict], default_sample_id: str, provider) -> tuple[dict, str]:
    """Ask the provider twice at temperature 0, then use the keyword router. Returns (route, mode)."""
    messages: list[dict[str, str]] = [{"role": "system", "content": ROUTING_SYSTEM}]
    for turn in history[-3:]:
        messages.append({"role": "user", "content": turn["question"]})
        messages.append({"role": "assistant", "content": turn["answer"]})
    messages.append({"role": "user", "content": question})
    for _ in range(2):
        content = provider.route(messages)
        parsed = parse_tool_call(content)
        if parsed:
            return parsed, "llm"
        messages.append({"role": "assistant", "content": content})
        messages.append({"role": "user", "content": RETRY_USER})
    return route_by_keywords(question, default_sample_id), "llm"


def _finish(
    question: str,
    route: dict,
    result: dict,
    text: str,
    mode: str,
    provider: str,
    http_429_count: int,
) -> dict:
    grounded = numbers_are_grounded(text, result)
    return {
        "question": question,
        "tool": route["tool"],
        "args": route["args"],
        "tool_result": result,
        "answer": text,
        "grounded": grounded,
        "mode": mode,
        "provider": provider,
        "http_429_count": http_429_count,
    }


def _error_result(
    question: str,
    provider_name: str,
    chain: list,
    error: str,
    route: dict | None = None,
    tool_result: dict | None = None,
) -> dict:
    return {
        "question": question,
        "tool": "" if route is None else route["tool"],
        "args": {} if route is None else route["args"],
        "tool_result": {} if tool_result is None else tool_result,
        "answer": "",
        "grounded": False,
        "mode": "error",
        "provider": provider_name,
        "http_429_count": _rate_limits(chain),
        "error": error or "provider unavailable",
    }


def _phrase_messages(question: str, tool: str, result: dict) -> list[dict[str, str]]:
    """Question, system instruction, and the tool JSON. Not the raw frame."""
    shown = result
    rows = result.get("rows") if isinstance(result, dict) else None
    if tool == "audit_devis_pdf" and isinstance(rows, list) and len(rows) > 8:
        shown = {key: value for key, value in result.items() if key != "rows"}
        shown["rows_preview"] = rows[:5]
    return [
        {"role": "system", "content": ANSWER_SYSTEM},
        {
            "role": "user",
            "content": "Question:\n" + question + "\n\nTool result JSON:\n" + json.dumps(shown, ensure_ascii=False),
        },
    ]


def answer(
    question: str,
    history: list[dict] | None = None,
    data=None,
    params: dict | None = None,
    *,
    provider: str | None = None,
    fallback: bool = True,
) -> dict:
    """Route, execute, phrase, then reject ungrounded numbers.

    NVIDIA falls back to Ollama, then to rules mode. The notice names the provider
    that actually answered.
    """
    load_env_file()
    history = list(history or [])
    default_id = top_sample_id(data)
    chain = build_providers(provider)
    if not fallback:
        chain = chain[:1]
    failures: list[str] = []
    last_error = ""
    used = None
    route = None
    mode = "rules"
    for candidate in chain:
        if isinstance(candidate, NullProvider):
            route = route_by_keywords(question, default_id)
            mode = "rules"
            used = candidate
            break
        try:
            route, mode = route_question(question, history, default_id, candidate)
            used = candidate
            break
        except ProviderUnavailable as exc:
            last_error = _public_error(exc)
            failures.append(candidate.failure_label)
    if route is None or used is None:
        return _error_result(question, chain[0].name, chain, last_error)
    route = sanitize_route(question, route, default_id)
    result = execute(route["tool"], route["args"], data=data, params=params)
    template = fallback_answer(question, route["tool"], result)
    limits = _rate_limits(chain)
    if isinstance(used, NullProvider) or mode == "rules" and isinstance(used, NullProvider):
        return _finish(question, route, result, _rules_text(failures, template), "rules", "rules", limits)
    messages = _phrase_messages(question, route["tool"], result)
    phrased = None
    phrase_name = used.name
    for candidate in chain[chain.index(used) :]:
        if isinstance(candidate, NullProvider):
            phrased = None
            break
        try:
            phrased = candidate.phrase(messages).strip()
            phrase_name = candidate.name
            break
        except ProviderUnavailable as exc:
            last_error = _public_error(exc)
            if candidate.failure_label not in failures:
                failures.append(candidate.failure_label)
            phrased = None
    limits = _rate_limits(chain)
    if phrased is None:
        if not fallback:
            return _error_result(question, chain[0].name, chain, last_error, route, result)
        return _finish(question, route, result, _rules_text(failures, template), "rules", "rules", limits)
    if numbers_are_grounded(phrased, result):
        notice = _provider_notice(phrase_name, failures)
        return _finish(
            question,
            route,
            result,
            f"{notice}\n{phrased}\n{DISCLAIMER}",
            "llm",
            phrase_name,
            limits,
        )
    logger.warning("Ungrounded number in the model answer. Using the template.")
    return _finish(
        question,
        route,
        result,
        f"[provider: rules]\n{template}\n{DISCLAIMER}",
        "rules",
        "rules",
        limits,
    )

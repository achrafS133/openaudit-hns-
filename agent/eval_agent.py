"""Run 10 fixed questions and print routing plus faithfulness from this execution."""

from __future__ import annotations

import argparse
import os
import statistics
import time
from pathlib import Path

from agent.agent import answer, numbers_are_grounded
from agent.data import top_sample_id
from agent.llm import DEFAULT_HOST, DEFAULT_MODEL
from agent.providers import load_env_file

QUESTIONS = [
    {
        "question": "Quelles lignes auditer le 2026-11-05 ?",
        "tool": "daily_audit_plan",
        "args": {"date": "2026-11-05", "capacity": 3},
    },
    {
        "question": "Pourquoi energy-loss-1805 est à risque ?",
        "tool": "explain_row",
        "args": {"sample_id": "energy-loss-1805"},
    },
    {
        "question": "ligne_C est-elle pire que ligne_A ?",
        "tool": "compare_segments",
        "args": {},
    },
    {
        "question": "علاش هاد السطر خطير؟",
        "tool": "explain_row",
        "args": {},
    },
    {
        "question": "Top 5 shifts on 2026-11-01",
        "tool": "top_k",
        "args": {"date": "2026-11-01", "k": 5},
    },
    {
        "question": "Summarize ligne_B on 2026-11-05",
        "tool": "segment_summary",
        "args": {"segment": "ligne_B", "date": "2026-11-05"},
    },
    {
        "question": "Compare 2026-11-05 and 2026-11-06",
        "tool": "compare_days",
        "args": {"date_a": "2026-11-05", "date_b": "2026-11-06"},
    },
    {
        "question": "Give me the audit plan for 2026-11-10 with capacity 3",
        "tool": "daily_audit_plan",
        "args": {"date": "2026-11-10", "capacity": 3},
    },
    {
        "question": "What is the mean score of ligne_A?",
        "tool": "segment_summary",
        "args": {"segment": "ligne_A"},
    },
    {
        "question": "Build the dashboard for 2026-11-05",
        "tool": "audit_dashboard",
        "args": {"date": "2026-11-05"},
    },
]


def _route_ok(expected: dict, actual_tool: str, actual_args: dict, risky_id: str) -> bool:
    if actual_tool != expected["tool"]:
        return False
    wanted = dict(expected["args"])
    if expected["question"].startswith("علاش"):
        wanted["sample_id"] = risky_id
    for key, value in wanted.items():
        if actual_args.get(key) != value:
            return False
    return True


def _scrub(text: str) -> str:
    marker = "nv" + "api-"
    if marker in text or "Bearer " in text:
        return "redacted"
    return text


def summarize_questions(records: list[dict]) -> dict[str, str]:
    """Aggregate one measured run. The caller supplies the records."""
    total = len(records)
    grounded_hits = sum(1 for row in records if row["grounded"])
    route_hits = sum(1 for row in records if row["routing_ok"])
    latencies = [float(row["latency"]) for row in records]
    rate_limits = sum(int(row["http_429_count"]) for row in records)
    grounded_pct = 100.0 * grounded_hits / total
    routing_pct = 100.0 * route_hits / total
    return {
        "grounded": f"{grounded_hits}/{total} = {grounded_pct:.1f}%",
        "routing": f"{route_hits}/{total} = {routing_pct:.1f}%",
        "median_latency": f"{statistics.median(latencies):.6f}",
        "http_429_count": str(rate_limits),
    }


def _ollama_probe() -> tuple[bool, str]:
    import socket
    from urllib.parse import urlparse

    host = os.environ.get("OLLAMA_HOST", DEFAULT_HOST)
    parsed = urlparse(host)
    hostname = parsed.hostname or "localhost"
    port = parsed.port or 11434
    try:
        with socket.create_connection((hostname, port), timeout=2):
            return True, ""
    except OSError:
        return False, f"Ollama is not accepting connections at {hostname}:{port}"


def _nvidia_ready() -> tuple[bool, str]:
    key = os.environ.get("NVIDIA_API_KEY", "").strip()
    router = os.environ.get("NVIDIA_ROUTER_MODEL", "").strip()
    phrase = os.environ.get("NVIDIA_PHRASE_MODEL", "").strip()
    if not key:
        return False, "NVIDIA_API_KEY is not set"
    if not router:
        return False, "NVIDIA_ROUTER_MODEL is not set"
    if not phrase:
        return False, "NVIDIA_PHRASE_MODEL is not set"
    return True, ""


def _model_label(provider_name: str) -> str:
    if provider_name == "ollama":
        return os.environ.get("OLLAMA_MODEL", DEFAULT_MODEL) or DEFAULT_MODEL
    if provider_name == "nvidia":
        router = os.environ.get("NVIDIA_ROUTER_MODEL", "").strip() or "unset"
        phrase = os.environ.get("NVIDIA_PHRASE_MODEL", "").strip() or "unset"
        return f"router {router}; phrase {phrase}"
    return "rules"


def _print_legacy() -> None:
    risky_id = top_sample_id()
    grounded_hits = 0
    route_hits = 0
    for index, item in enumerate(QUESTIONS, start=1):
        result = answer(item["question"])
        faithful = numbers_are_grounded(result["answer"], result["tool_result"])
        routed = _route_ok(item, result["tool"], result["args"], risky_id)
        grounded_hits += int(faithful)
        route_hits += int(routed)
        print(f"Q{index}: {item['question']}")
        print(f"tool: {result['tool']} args={result['args']} mode={result['mode']}")
        print(result["answer"])
        print(f"faithfulness: {faithful} | routing_ok: {routed}")
        print("-" * 60)
    total = len(QUESTIONS)
    grounded_pct = 100.0 * grounded_hits / total
    routing_pct = 100.0 * route_hits / total
    print(f"grounded_answers: {grounded_hits}/{total} = {grounded_pct:.1f}%")
    print(f"correct_tool_routing: {route_hits}/{total} = {routing_pct:.1f}%")


def evaluate(provider_name: str) -> dict[str, str]:
    """Measure one provider on the fixed 10 questions. Fallback stays off."""
    model = _model_label(provider_name)
    if provider_name == "ollama":
        ready, reason = _ollama_probe()
        if not ready:
            return _skipped("ollama", model, reason)
    if provider_name == "nvidia":
        ready, reason = _nvidia_ready()
        if not ready:
            return _skipped("nvidia", model, reason)
    risky_id = top_sample_id()
    records: list[dict] = []
    for index, item in enumerate(QUESTIONS, start=1):
        started = time.perf_counter()
        result = answer(item["question"], provider=provider_name, fallback=False)
        latency = time.perf_counter() - started
        if result.get("mode") == "error":
            faithful = False
        else:
            faithful = numbers_are_grounded(result["answer"], result["tool_result"])
        routed = bool(result.get("tool")) and _route_ok(item, result["tool"], result["args"], risky_id)
        records.append(
            {
                "grounded": faithful,
                "routing_ok": routed,
                "latency": latency,
                "http_429_count": int(result.get("http_429_count") or 0),
                "mode": result.get("mode", ""),
            }
        )
        error = _scrub(str(result.get("error", "")))
        print(
            f"Q{index} {provider_name}: tool={result.get('tool')} mode={result.get('mode')} "
            f"provider={result.get('provider')} faithfulness={faithful} routing_ok={routed} "
            f"latency_s={latency:.3f} http_429={result.get('http_429_count', 0)} {error}".rstrip()
        )
    summary = summarize_questions(records)
    errors = sum(1 for row in records if row["mode"] == "error")
    note = f"errors: {errors}" if errors else ""
    return {
        "provider": provider_name,
        "model": model,
        "status": "run",
        "reason": note,
        **summary,
    }


def _skipped(provider_name: str, model: str, reason: str) -> dict[str, str]:
    return {
        "provider": provider_name,
        "model": model,
        "status": "not run",
        "reason": reason,
        "grounded": "not run",
        "routing": "not run",
        "median_latency": "not run",
        "http_429_count": "not run",
    }


def write_report(path: Path, rows: list[dict[str, str]]) -> None:
    lines = [
        "# Provider evaluation",
        "",
        "Same 10 questions as `python -m agent.eval_agent`. "
        "Fallback is off, so each row is that provider only. "
        "A figure that was not measured is `not run`.",
        "",
        "| provider | model | grounded-answer rate | routing accuracy | median latency (s) | 429 count | note |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        note = row.get("reason", "")
        if row.get("status") == "not run":
            note = "not run: " + note
        cells = [
            row["provider"],
            row["model"],
            row["grounded"],
            row["routing"],
            row["median_latency"],
            row["http_429_count"],
            note,
        ]
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")
    text = "\n".join(lines)
    marker = "nv" + "api-"
    if marker in text or "Bearer " in text:
        raise RuntimeError("refusing to write a report that contains a secret")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run 10 fixed audit questions.")
    parser.add_argument(
        "--provider",
        action="append",
        choices=["ollama", "nvidia", "none"],
        help="Provider to measure. Repeat for more than one. Fallback is off.",
    )
    parser.add_argument("--report", default="", help="Write the provider table to this path.")
    args = parser.parse_args(argv)
    load_env_file()
    if not args.provider:
        _print_legacy()
        return
    rows = [evaluate(name) for name in args.provider]
    if args.report:
        write_report(Path(args.report), rows)


if __name__ == "__main__":
    main()

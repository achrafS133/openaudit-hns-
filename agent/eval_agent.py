"""Run 10 fixed questions and print routing plus faithfulness from this execution."""

from __future__ import annotations

from agent.agent import answer, numbers_are_grounded
from agent.data import top_sample_id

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


def main() -> None:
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


if __name__ == "__main__":
    main()

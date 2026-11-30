"""Tool, router, guardrail, and fallback tests. No Ollama process required."""

from __future__ import annotations

import pandas as pd
import pytest

from agent.agent import answer, numbers_are_grounded, route_by_keywords, ungrounded_numbers
from agent.data import prepare_frame, top_sample_id
from agent.fallback import fallback_answer
from agent.llm import OllamaUnavailable
from agent.tools import (
    ACTIONS,
    compare_days,
    compare_segments,
    daily_audit_plan,
    execute,
    explain_row,
    segment_summary,
    top_k,
)

PARAMS = {
    "numeric": ["consumption_gap_pct", "idle_time_pct", "load_variability_pct"],
    "mean": [0.0, 0.0, 0.0],
    "scale": [1.0, 1.0, 1.0],
    "intercept": 0.0,
    "coefficients": {
        "consumption_gap_pct": 0.5,
        "idle_time_pct": 0.1,
        "load_variability_pct": 0.2,
    },
    "segment_coefficients": {"ligne_A": 0.3, "ligne_B": -0.1, "ligne_C": 0.0},
}


def tiny_frame() -> pd.DataFrame:
    rows = [
        ("s1", "2026-11-05", "ligne_A", 80, 10, 10, 0.9, 1, "yes"),
        ("s2", "2026-11-05", "ligne_A", 20, 70, 10, 0.5, 2, "yes"),
        ("s3", "2026-11-05", "ligne_B", 10, 10, 90, 0.4, 3, "no"),
        ("s4", "2026-11-05", "ligne_C", 10, 10, 10, 0.1, 4, "no"),
        ("s5", "2026-11-06", "ligne_C", 50, 50, 50, 0.6, 5, "yes"),
        ("s6", "2026-11-06", "ligne_B", 5, 5, 5, 0.2, 6, "no"),
    ]
    frame = pd.DataFrame(
        rows,
        columns=[
            "sample_id",
            "observation_date",
            "segment",
            "consumption_gap_pct",
            "idle_time_pct",
            "load_variability_pct",
            "score",
            "rank",
            "prediction",
        ],
    )
    return prepare_frame(frame)


@pytest.fixture
def frame() -> pd.DataFrame:
    return tiny_frame()


def test_top_k_order(frame: pd.DataFrame) -> None:
    result = top_k(date="2026-11-05", k=2, data=frame)
    assert [row["sample_id"] for row in result["rows"]] == ["s1", "s2"]
    assert result["rows"][0]["score"] == pytest.approx(0.9)


def test_segment_means(frame: pd.DataFrame) -> None:
    summary = segment_summary("ligne_A", data=frame)
    assert summary["count"] == 2
    assert summary["mean_score"] == pytest.approx(0.7)
    assert summary["high_risk_share"] == pytest.approx(1.0)
    assert summary["mean_consumption_gap_pct"] == pytest.approx(50)
    ranking = compare_segments(data=frame)
    assert [item["segment"] for item in ranking["segments"]] == ["ligne_A", "ligne_C", "ligne_B"]
    assert ranking["segments"][0]["mean_score"] == pytest.approx(0.7)
    assert ranking["segments"][1]["mean_score"] == pytest.approx(0.35)


def test_compare_days(frame: pd.DataFrame) -> None:
    result = compare_days("2026-11-05", "2026-11-06", data=frame)
    assert result["mean_score_a"] == pytest.approx(0.475)
    assert result["mean_score_b"] == pytest.approx(0.4)
    assert result["mean_score_change"] == pytest.approx(-0.075)
    assert result["high_risk_share_change"] == pytest.approx(0.0)


def test_explain_and_audit_action(frame: pd.DataFrame) -> None:
    explained = explain_row("s1", data=frame, params=PARAMS)
    assert [item["feature"] for item in explained["drivers"]] == [
        "consumption_gap_pct",
        "load_variability_pct",
        "idle_time_pct",
    ]
    assert explained["drivers"][0]["direction"] == "raises"
    assert explained["drivers"][0]["raw_pct"] == pytest.approx(80)
    plan = daily_audit_plan("2026-11-05", capacity=3, data=frame, params=PARAMS)
    by_id = {row["sample_id"]: row for row in plan["rows"]}
    assert by_id["s1"]["action"] == ACTIONS["consumption_gap_pct"]
    assert by_id["s3"]["action"] == ACTIONS["load_variability_pct"]
    assert plan["by_segment"]["ligne_A"] == ["s1", "s2"]


def test_unknown_inputs_return_error(frame: pd.DataFrame) -> None:
    assert "error" in explain_row("missing", data=frame, params=PARAMS)
    assert "error" in top_k(date="1999-01-01", data=frame)
    assert "error" in segment_summary("ligne_Z", data=frame)
    assert "error" in execute("not_a_tool", data=frame)


def test_keyword_router_maps_five_questions() -> None:
    cases = [
        ("Quelles lignes auditer le 2026-11-05 ?", "daily_audit_plan", {"date": "2026-11-05", "capacity": 3}),
        ("Pourquoi energy-loss-1805 est à risque ?", "explain_row", {"sample_id": "energy-loss-1805"}),
        ("ligne_C est-elle pire que ligne_A ?", "compare_segments", {}),
        ("Top 5 shifts on 2026-11-01", "top_k", {"date": "2026-11-01", "k": 5}),
        ("علاش هاد السطر خطير؟", "explain_row", {"sample_id": "energy-loss-2247"}),
    ]
    for question, tool, args in cases:
        route = route_by_keywords(question, "energy-loss-2247")
        assert route["tool"] == tool
        for key, value in args.items():
            assert route["args"][key] == value


def test_null_arguments_are_removed() -> None:
    from agent.agent import sanitize_route

    top = sanitize_route(
        "Top 5 shifts on 2026-11-01",
        {"tool": "top_k", "args": {"date": "2026-11-01", "k": 5, "segment": "ligne_A"}},
        "energy-loss-2247",
    )
    assert "segment" not in top["args"]
    summary = sanitize_route(
        "What is the mean score of ligne_A?",
        {"tool": "segment_summary", "args": {"segment": "ligne_A", "date": "null"}},
        "energy-loss-2247",
    )
    assert "date" not in summary["args"]
    explained = sanitize_route(
        "علاش هاد السطر خطير؟",
        {"tool": "explain_row", "args": {"sample_id": "null"}},
        "energy-loss-2247",
    )
    assert explained["args"]["sample_id"] == "energy-loss-2247"


def test_one_decimal_feature_percent_is_grounded() -> None:
    payload = {"mean_consumption_gap_pct": 34.611111111111114}
    assert numbers_are_grounded("mean gap 34.6%", payload)
    assert ungrounded_numbers("mean gap 34.6%", payload) == []


def test_guardrail_accepts_and_rejects() -> None:
    payload = {"score": 0.5, "count": 3, "sample_id": "energy-loss-1805"}
    assert numbers_are_grounded("score 0.50 and 3 rows for energy-loss-1805", payload)
    assert ungrounded_numbers("score 0.50 and 9 rows", payload) == ["9"]


def test_fallback_uses_only_tool_numbers(frame: pd.DataFrame) -> None:
    result = segment_summary("ligne_A", data=frame)
    text = fallback_answer("What is the mean score of ligne_A?", "segment_summary", result)
    assert numbers_are_grounded(text, result)
    plan = daily_audit_plan("2026-11-05", capacity=1, data=frame, params=PARAMS)
    plan_text = fallback_answer("Quelles lignes auditer le 2026-11-05 ?", "daily_audit_plan", plan)
    assert numbers_are_grounded(plan_text, plan)


def test_charts_follow_the_tool_result() -> None:
    import matplotlib.pyplot as plt

    from agent.charts import figures_for

    figures = figures_for(
        "top_k",
        {"date": "2026-11-05", "rows": [{"sample_id": "energy-loss-1", "score": 0.9, "rank": 1}]},
    )
    assert len(figures) == 2
    assert figures[1].axes[0].get_title().startswith("Priorité")
    plt.close("all")


def test_dashboard_report_uses_tool_numbers(frame: pd.DataFrame, tmp_path) -> None:
    report = execute(
        "audit_dashboard",
        {"date": "2026-11-05", "capacity": 2, "output_dir": str(tmp_path)},
        data=frame,
        params=PARAMS,
    )
    assert report["count"] == 4
    assert report["mean_score"] == pytest.approx(0.475)
    written = tmp_path / "audit_dashboard_2026-11-05.html"
    assert written.is_file()
    page = written.read_text(encoding="utf-8")
    assert "s1" in page
    assert ACTIONS["consumption_gap_pct"] in page


def test_agent_falls_back_when_ollama_is_down(monkeypatch: pytest.MonkeyPatch, frame: pd.DataFrame) -> None:
    def boom(*args, **kwargs):
        raise OllamaUnavailable("down")

    monkeypatch.setattr("agent.llm.chat", boom)
    result = answer("Pourquoi energy-loss-1805 est à risque ?", data=frame, params=PARAMS)
    assert result["tool"] == "explain_row"
    assert "[mode règles: Ollama indisponible]" in result["answer"]
    assert "[provider: rules]" in result["answer"]
    assert result["provider"] == "rules"
    assert result["grounded"] is True


def test_agent_discards_ungrounded_llm_answer(monkeypatch: pytest.MonkeyPatch, frame: pd.DataFrame, caplog) -> None:
    calls = {"n": 0}

    def scripted(*args, **kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            return '{"tool": "segment_summary", "args": {"segment": "ligne_A"}}'
        return "The mean score is 9.99."

    monkeypatch.setattr("agent.llm.chat", scripted)
    with caplog.at_level("WARNING"):
        result = answer("What is the mean score of ligne_A?", data=frame, params=PARAMS)
    assert "9.99" not in result["answer"]
    assert result["grounded"] is True
    assert result["mode"] == "rules"
    assert "Ungrounded" in caplog.text


def test_devis_pdf_keeps_model_line_time_and_user_flag(frame: pd.DataFrame, tmp_path) -> None:
    from agent.agent import sanitize_route

    result = execute(
        "audit_devis_pdf",
        {
            "decisions": [
                {"sample_id": "s1", "audit": True},
                {"sample_id": "s3", "audit": False},
            ],
            "output_dir": str(tmp_path),
        },
        data=frame,
    )
    assert "error" not in result
    assert result["score_model"] == "logistique_calibree"
    assert result["audit_yes"] == 1
    assert result["audit_no"] == 1
    assert result["rows"][0]["segment"] == "ligne_A"
    assert result["rows"][0]["observation_date"] == "2026-11-05"
    assert result["rows"][0]["audit"] == "oui"
    assert result["rows"][0]["audit_source"] == "demande"
    assert result["rows"][1]["audit"] == "non"
    written = tmp_path / "devis_audit_all.pdf"
    assert written.is_file()
    assert written.read_bytes().startswith(b"%PDF")
    text = fallback_answer("devis audit", "audit_devis_pdf", result)
    assert numbers_are_grounded(text, result)
    route = sanitize_route(
        "devis audit energy-loss-2247 oui et energy-loss-1801 non",
        {"tool": "top_k", "args": {"k": 5}},
        "s1",
    )
    assert route["tool"] == "audit_devis_pdf"
    flags = {item["sample_id"]: item["audit"] for item in route["args"]["decisions"]}
    assert flags["energy-loss-2247"] is True
    assert flags["energy-loss-1801"] is False
    missing = execute(
        "audit_devis_pdf",
        {"decisions": [{"sample_id": "energy-loss-9999", "audit": True}], "output_dir": str(tmp_path)},
        data=frame,
    )
    assert "error" in missing


def test_devis_quantities_are_grounded(tmp_path) -> None:
    from agent.devis import DevisParams, build_devis

    params = DevisParams(hours_per_audit=4.0, hourly_rate=350.0)
    devis = build_devis(date="2026-11-05", capacity=3, params=params, output_dir=tmp_path)
    assert "error" not in devis
    assert len(devis["line_items"]) == 3
    assert devis["total_hours"] == pytest.approx(12.0)
    assert devis["total_amount"] == pytest.approx(4200.0)
    assert devis["reference"] == "OA-20261105"
    written = tmp_path / "devis_2026-11-05.html"
    assert written.is_file()
    page = written.read_text(encoding="utf-8")
    assert "OpenAudit" in page or "Open<span>Audit" in page
    for item in devis["line_items"]:
        assert item["sample_id"] in page


def test_devis_rejects_bad_params(tmp_path) -> None:
    from agent.devis import DevisParams, build_devis

    bad = build_devis(date="2026-11-05", params=DevisParams(hours_per_audit=0.0), output_dir=tmp_path)
    assert "error" in bad


def test_official_submission_contract() -> None:
    from agent.data import load_audit_frame

    frame = load_audit_frame()
    assert len(frame) == 600
    assert frame["sample_id"].is_unique
    assert frame["score"].between(0, 1).all()
    assert "target" not in frame.columns
    assert top_sample_id(frame) == frame.sort_values("rank").iloc[0]["sample_id"]

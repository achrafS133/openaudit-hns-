"""NVIDIA and provider-chain tests. requests is mocked. No socket."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd
import pytest
import requests

from agent.agent import ANSWER_SYSTEM, ROUTING_SYSTEM, answer
from agent.data import prepare_frame
from agent.llm import OllamaUnavailable
from agent.providers import (
    NvidiaProvider,
    OllamaProvider,
    ProviderUnavailable,
    chat_completions_url,
    collapse_system,
    list_model_ids,
    models_url,
)

ROOT = Path(__file__).resolve().parents[1]
TEST_KEY = "unit-test-key"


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


class FakeResponse:
    def __init__(self, status_code: int, payload: object | None = None, broken: bool = False) -> None:
        self.status_code = status_code
        self._payload = payload
        self._broken = broken

    def json(self) -> object:
        if self._broken:
            raise ValueError("malformed")
        return self._payload


def _nvidia_env(monkeypatch: pytest.MonkeyPatch, phrase: str | None = "phrase-test") -> None:
    monkeypatch.setenv("LLM_PROVIDER", "nvidia")
    monkeypatch.setenv("NVIDIA_API_KEY", TEST_KEY)
    monkeypatch.setenv("NVIDIA_ROUTER_MODEL", "router-test")
    monkeypatch.setenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
    monkeypatch.setenv("NVIDIA_TIMEOUT", "5")
    monkeypatch.setenv("NVIDIA_MAX_RETRIES", "3")
    if phrase is None:
        monkeypatch.setenv("NVIDIA_PHRASE_MODEL", "")
    else:
        monkeypatch.setenv("NVIDIA_PHRASE_MODEL", phrase)


def _assert_test_key(headers: dict | None) -> None:
    if not headers or headers.get("Authorization") != f"Bearer {TEST_KEY}":
        raise AssertionError("Authorization header did not match the test key")
    public = {key: value for key, value in headers.items() if key.lower() != "authorization"}
    if TEST_KEY in json.dumps(public):
        raise AssertionError("test key leaked outside Authorization")


def test_urls_use_the_versioned_base(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
    assert chat_completions_url() == "https://integrate.api.nvidia.com/v1/chat/completions"
    assert models_url() == "https://integrate.api.nvidia.com/v1/models"
    monkeypatch.setenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com")
    assert models_url() == "https://integrate.api.nvidia.com/v1/models"


def test_collapse_system_keeps_a_single_system_message() -> None:
    from agent.providers import RETRY_USER

    collapsed = collapse_system(
        [
            {"role": "system", "content": "route"},
            {"role": "system", "content": "again"},
            {"role": "user", "content": "Top 5"},
            {"role": "user", "content": RETRY_USER},
        ]
    )
    assert [item["role"] for item in collapsed].count("system") == 1
    assert collapsed[0]["content"] == "route\n\nagain\n\n" + RETRY_USER
    assert collapsed[1] == {"role": "user", "content": "Top 5"}


def test_ollama_provider_calls_chat_at_temperature_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict = {}

    def fake(messages, temperature=0):
        seen["messages"] = messages
        seen["temperature"] = temperature
        return "ok"

    monkeypatch.setattr("agent.llm.chat", fake)
    messages = [{"role": "system", "content": "a"}, {"role": "user", "content": "b"}]
    assert OllamaProvider().route(messages) == "ok"
    assert seen["temperature"] == 0
    assert seen["messages"] == messages
    assert OllamaProvider().phrase(messages) == "ok"


def test_missing_key_does_not_call_the_network(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("NVIDIA_API_KEY", raising=False)
    monkeypatch.setenv("NVIDIA_ROUTER_MODEL", "router-test")
    calls: list[int] = []
    monkeypatch.setattr("agent.providers.requests.post", lambda *args, **kwargs: calls.append(1))
    with pytest.raises(ProviderUnavailable, match="NVIDIA_API_KEY is not set"):
        NvidiaProvider().route([{"role": "user", "content": "hi"}])
    assert calls == []


def test_missing_router_model_names_the_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NVIDIA_API_KEY", TEST_KEY)
    monkeypatch.setenv("NVIDIA_ROUTER_MODEL", "")
    with pytest.raises(ProviderUnavailable, match="NVIDIA_ROUTER_MODEL is not set"):
        NvidiaProvider().route([{"role": "user", "content": "hi"}])


def test_phrase_model_falls_back_to_the_router(monkeypatch: pytest.MonkeyPatch) -> None:
    _nvidia_env(monkeypatch, phrase=None)
    captured: dict = {}

    def fake_post(url, json=None, headers=None, timeout=None):
        captured["body"] = json
        _assert_test_key(headers)
        return FakeResponse(200, {"choices": [{"message": {"content": "ok"}}]})

    monkeypatch.setattr("agent.providers.requests.post", fake_post)
    assert NvidiaProvider().phrase([{"role": "user", "content": "hi"}]) == "ok"
    assert captured["body"]["model"] == "router-test"


def _scripted_post(payloads: list[FakeResponse]):
    calls: list[dict] = []

    def fake_post(url, json=None, headers=None, timeout=None):
        _assert_test_key(headers)
        calls.append({"url": url, "body": json, "timeout": timeout})
        response = payloads[len(calls) - 1]
        return response

    return calls, fake_post


def test_success_is_temperature_zero_and_not_streaming(monkeypatch: pytest.MonkeyPatch) -> None:
    _nvidia_env(monkeypatch)
    calls, fake_post = _scripted_post(
        [FakeResponse(200, {"choices": [{"message": {"content": '{"tool":"top_k","args":{"k":5}}'}}]})]
    )
    monkeypatch.setattr("agent.providers.requests.post", fake_post)
    text = NvidiaProvider().route(
        [{"role": "system", "content": "sys"}, {"role": "user", "content": "Top 5"}]
    )
    assert "top_k" in text
    body = calls[0]["body"]
    assert set(body) == {"model", "messages", "temperature", "stream"}
    assert body["temperature"] == 0
    assert body["stream"] is False
    assert body["model"] == "router-test"
    assert calls[0]["timeout"] == 5.0
    assert calls[0]["url"].endswith("/chat/completions")
    assert TEST_KEY not in calls[0]["url"]


@pytest.mark.parametrize(
    ("status", "fragment"),
    [(401, "401"), (403, "403"), (404, "404")],
)
def test_http_status_errors_hide_the_key(monkeypatch: pytest.MonkeyPatch, status: int, fragment: str) -> None:
    _nvidia_env(monkeypatch)
    monkeypatch.setattr(
        "agent.providers.requests.post",
        lambda *args, **kwargs: FakeResponse(status, {"error": TEST_KEY}),
    )
    with pytest.raises(ProviderUnavailable) as caught:
        NvidiaProvider().route([{"role": "user", "content": "hi"}])
    message = str(caught.value)
    assert fragment in message
    assert TEST_KEY not in message


def test_timeout_has_a_clear_message(monkeypatch: pytest.MonkeyPatch) -> None:
    _nvidia_env(monkeypatch)

    def raise_timeout(*args, **kwargs):
        raise requests.Timeout("timed out")

    monkeypatch.setattr("agent.providers.requests.post", raise_timeout)
    with pytest.raises(ProviderUnavailable, match="timed out") as caught:
        NvidiaProvider().route([{"role": "user", "content": "hi"}])
    assert TEST_KEY not in str(caught.value)


def test_malformed_json(monkeypatch: pytest.MonkeyPatch) -> None:
    _nvidia_env(monkeypatch)
    monkeypatch.setattr(
        "agent.providers.requests.post",
        lambda *args, **kwargs: FakeResponse(200, broken=True),
    )
    with pytest.raises(ProviderUnavailable, match="not JSON") as caught:
        NvidiaProvider().phrase([{"role": "system", "content": "s"}, {"role": "user", "content": "q"}])
    assert TEST_KEY not in str(caught.value)


def test_429_then_success_backs_off(monkeypatch: pytest.MonkeyPatch) -> None:
    _nvidia_env(monkeypatch)
    slept: list[float] = []
    monkeypatch.setattr("agent.providers.time.sleep", lambda delay: slept.append(delay))
    responses = [
        FakeResponse(429, {"error": "slow down"}),
        FakeResponse(200, {"choices": [{"message": {"content": "ok"}}]}),
    ]
    calls, fake_post = _scripted_post(responses)
    monkeypatch.setattr("agent.providers.requests.post", fake_post)
    provider = NvidiaProvider()
    assert provider.route([{"role": "user", "content": "hi"}]) == "ok"
    assert provider.http_429_count == 1
    assert len(calls) == 2
    assert len(slept) == 1
    assert slept[0] > 0


def test_list_model_ids_prints_ids_only(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("NVIDIA_API_KEY", TEST_KEY)
    monkeypatch.setenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")

    def fake_get(url, headers=None, timeout=None):
        assert url == "https://integrate.api.nvidia.com/v1/models"
        _assert_test_key(headers)
        return FakeResponse(200, {"data": [{"id": "alpha"}, {"id": "beta"}, {"id": ""}]})

    monkeypatch.setattr("agent.providers.requests.get", fake_get)
    assert list_model_ids() == ["alpha", "beta"]
    import runpy

    with pytest.raises(SystemExit) as caught:
        runpy.run_path(str(ROOT / "scripts" / "list_nvidia_models.py"), run_name="__main__")
    assert caught.value.code in (0, None)
    output = capsys.readouterr().out
    marker = "nv" + "api-"
    if marker in output or "Bearer " in output or TEST_KEY in output:
        raise AssertionError("model list printed a secret")
    assert output.splitlines() == ["alpha", "beta"]


def test_python_sources_do_not_embed_a_key_or_model_id() -> None:
    marker = "nv" + "api-"
    family = "nemo" + "tron"
    skip = {".venv", "venv", ".git", "__pycache__", ".pytest_cache"}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [name for name in dirnames if name not in skip]
        for name in filenames:
            if not name.endswith(".py"):
                continue
            text = (Path(dirpath) / name).read_text(encoding="utf-8")
            assert marker not in text
            assert family not in text


def test_default_provider_is_ollama(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    calls = {"chat": 0, "post": 0}

    def fake_chat(messages, temperature=0):
        calls["chat"] += 1
        if calls["chat"] == 1:
            return '{"tool": "segment_summary", "args": {"segment": "ligne_A"}}'
        return "The mean score is 0.70."

    def fake_post(*args, **kwargs):
        calls["post"] += 1
        raise AssertionError("default provider must not call NVIDIA")

    monkeypatch.setattr("agent.llm.chat", fake_chat)
    monkeypatch.setattr("agent.providers.requests.post", fake_post)
    result = answer("What is the mean score of ligne_A?", data=tiny_frame(), params=PARAMS)
    assert result["provider"] == "ollama"
    assert result["tool"] == "segment_summary"
    assert "[provider: ollama]" in result["answer"]
    assert calls["post"] == 0


def test_nvidia_payload_is_the_question_and_tool_result(monkeypatch: pytest.MonkeyPatch) -> None:
    _nvidia_env(monkeypatch)
    frame = tiny_frame()
    question = "Pourquoi s1 est à risque ?"
    calls: list[dict] = []

    def fake_post(url, json=None, headers=None, timeout=None):
        _assert_test_key(headers)
        calls.append(json)
        if len(calls) == 1:
            content = '{"tool": "explain_row", "args": {"sample_id": "s1"}}'
        else:
            content = "s1 score 0.90"
        return FakeResponse(200, {"choices": [{"message": {"content": content}}]})

    monkeypatch.setattr("agent.providers.requests.post", fake_post)
    result = answer(question, data=frame, params=PARAMS, provider="nvidia", fallback=False)
    assert result["provider"] == "nvidia"
    assert result["tool"] == "explain_row"
    route_messages = calls[0]["messages"]
    phrase_messages = calls[1]["messages"]
    assert [item["role"] for item in route_messages].count("system") == 1
    assert route_messages[0]["content"] == ROUTING_SYSTEM
    assert route_messages[-1]["content"] == question
    assert [item["role"] for item in phrase_messages] == ["system", "user"]
    assert phrase_messages[0]["content"] == ANSWER_SYSTEM
    user = phrase_messages[1]["content"]
    assert user.startswith("Question:\n" + question + "\n\nTool result JSON:\n")
    parsed = json.loads(user.split("Tool result JSON:\n", 1)[1])
    assert parsed == result["tool_result"]
    blob = json.dumps(calls)
    for other in ("s2", "s3", "s4", "s5", "s6"):
        assert other not in blob
    train = (ROOT / "data" / "raw" / "energy_shifts_train.csv").read_text(encoding="utf-8").splitlines()
    evaluation = (ROOT / "data" / "raw" / "energy_shifts_evaluation.csv").read_text(encoding="utf-8").splitlines()
    assert train[0] not in blob
    assert evaluation[0] not in blob
    assert train[1].split(",")[0] not in blob
    assert evaluation[1].split(",")[0] not in blob
    assert calls[0]["temperature"] == 0
    assert calls[0]["stream"] is False
    assert "enable_thinking" not in calls[0]
    assert "top_p" not in calls[0]


def test_nvidia_falls_back_to_ollama(monkeypatch: pytest.MonkeyPatch) -> None:
    _nvidia_env(monkeypatch)

    def raise_timeout(*args, **kwargs):
        raise requests.Timeout("timed out")

    def fake_chat(messages, temperature=0):
        if any(message["role"] == "system" and "route" in message["content"].lower() for message in messages):
            return '{"tool": "segment_summary", "args": {"segment": "ligne_A"}}'
        return "The mean score is 0.70."

    monkeypatch.setattr("agent.providers.requests.post", raise_timeout)
    monkeypatch.setattr("agent.llm.chat", fake_chat)
    result = answer("What is the mean score of ligne_A?", data=tiny_frame(), params=PARAMS)
    assert result["provider"] == "ollama"
    assert result["tool"] == "segment_summary"
    assert "[provider: ollama; NVIDIA indisponible]" in result["answer"]
    assert result["grounded"] is True


def test_nvidia_and_ollama_failure_uses_rules(monkeypatch: pytest.MonkeyPatch) -> None:
    _nvidia_env(monkeypatch)
    monkeypatch.setattr(
        "agent.providers.requests.post",
        lambda *args, **kwargs: (_ for _ in ()).throw(requests.Timeout("timed out")),
    )

    def boom(*args, **kwargs):
        raise OllamaUnavailable("down")

    monkeypatch.setattr("agent.llm.chat", boom)
    result = answer("Pourquoi cette row est à risque ?", data=tiny_frame(), params=PARAMS)
    assert result["provider"] == "rules"
    assert result["tool"] == "explain_row"
    assert "[mode règles: NVIDIA indisponible; Ollama indisponible]" in result["answer"]
    assert "[provider: rules]" in result["answer"]
    assert result["grounded"] is True


def test_rules_mode_skips_both_models(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "none")

    def fail_post(*args, **kwargs):
        raise AssertionError("rules mode must not call NVIDIA")

    def fail_chat(*args, **kwargs):
        raise AssertionError("rules mode must not call Ollama")

    monkeypatch.setattr("agent.providers.requests.post", fail_post)
    monkeypatch.setattr("agent.llm.chat", fail_chat)
    result = answer("What is the mean score of ligne_A?", data=tiny_frame(), params=PARAMS)
    assert result["provider"] == "rules"
    assert result["mode"] == "rules"
    assert "[mode règles: provider rules]" in result["answer"]
    assert "[provider: rules]" in result["answer"]
    assert result["grounded"] is True


def test_summarize_and_skipped_report(tmp_path: Path) -> None:
    from agent.eval_agent import summarize_questions, write_report

    summary = summarize_questions(
        [
            {"grounded": True, "routing_ok": True, "latency": 1.0, "http_429_count": 0, "mode": "llm"},
            {"grounded": False, "routing_ok": False, "latency": 3.0, "http_429_count": 2, "mode": "error"},
        ]
    )
    assert summary["grounded"] == "1/2 = 50.0%"
    assert summary["routing"] == "1/2 = 50.0%"
    assert summary["median_latency"] == "2.000000"
    assert summary["http_429_count"] == "2"
    destination = tmp_path / "report.md"
    write_report(
        destination,
        [
            {
                "provider": "ollama",
                "model": "llama3.2",
                "status": "not run",
                "reason": "Ollama is down",
                "grounded": "not run",
                "routing": "not run",
                "median_latency": "not run",
                "http_429_count": "not run",
            }
        ],
    )
    text = destination.read_text(encoding="utf-8")
    assert "not run: Ollama is down" in text
    assert "%" not in text


def test_fallback_disabled_returns_the_nvidia_error(monkeypatch: pytest.MonkeyPatch) -> None:
    _nvidia_env(monkeypatch)
    monkeypatch.setattr(
        "agent.providers.requests.post",
        lambda *args, **kwargs: FakeResponse(401, {"error": TEST_KEY}),
    )
    result = answer(
        "What is the mean score of ligne_A?",
        data=tiny_frame(),
        params=PARAMS,
        provider="nvidia",
        fallback=False,
    )
    assert result["mode"] == "error"
    assert result["grounded"] is False
    assert "401" in result["error"]
    assert TEST_KEY not in result["error"]

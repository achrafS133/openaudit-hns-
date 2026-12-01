"""Streamlit AppTest smoke tests (no network, no live LLM)."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
APP_TIMEOUT = 45


def test_app_main_smoke() -> None:
    at = AppTest.from_file(str(ROOT / "app.py"))
    at.run(timeout=APP_TIMEOUT)
    assert not at.exception
    captions = " ".join(c.value for c in at.caption)
    assert "submission.csv" in captions
    assert at.slider[0].label == "audits per day"


def test_savings_page_smoke() -> None:
    at = AppTest.from_file(str(ROOT / "pages" / "2_Gains_estimes.py"))
    at.run(timeout=APP_TIMEOUT)
    assert not at.exception
    assert at.metric[0].label == "Shifts audités / an"


def test_agent_dashboard_smoke(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "none")
    at = AppTest.from_file(str(ROOT / "agent" / "dashboard.py"))
    at.run(timeout=APP_TIMEOUT)
    assert not at.exception
    assert at.chat_input[0].placeholder


def test_ui_theme_module_present() -> None:
    source = (ROOT / "ui" / "theme.py").read_text(encoding="utf-8")
    assert "inject_theme" in source
    assert "MISSION_CONTROL_CSS" in source
    app_source = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "inject_theme" in app_source
    assert "metrics_for_audit_count" in app_source
    assert 'evaluation["target"]' not in app_source
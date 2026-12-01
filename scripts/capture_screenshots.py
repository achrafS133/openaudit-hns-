#!/usr/bin/env python3
"""Capture Streamlit UI PNGs for README (maintainer-only; requires playwright)."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "img"
APP_PORT = 8501
AGENT_PORT = 8502
BASE = f"http://127.0.0.1:{APP_PORT}"
AGENT_BASE = f"http://127.0.0.1:{AGENT_PORT}"

TABS = {
    "app-ranking.png": "Classement",
    "app-drivers.png": "Explications",
    "app-capacity.png": "Capacité",
    "app-lines.png": "Lignes",
    "app-cv.png": "CV",
    "app-manual.png": "Test shift",
}


def _wait_server(url: str, proc: subprocess.Popen[bytes], seconds: float = 90) -> None:
    import urllib.error
    import urllib.request

    deadline = time.time() + seconds
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"streamlit exited early code {proc.returncode}")
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.5)
    raise TimeoutError(f"server not ready at {url}")


def _py() -> str:
    venv = ROOT / ".venv" / "Scripts" / "python.exe"
    return str(venv if venv.is_file() else Path(sys.executable))


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture OpenAudit Streamlit screenshots")
    parser.add_argument("--skip-agent", action="store_true")
    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Install: pip install -r requirements-dev.txt && playwright install chromium", file=sys.stderr)
        return 1

    env = os.environ.copy()
    env["LLM_PROVIDER"] = "none"
    py = _py()
    app_proc = subprocess.Popen(
        [
            py,
            "-m",
            "streamlit",
            "run",
            str(ROOT / "app.py"),
            "--server.port",
            str(APP_PORT),
            "--server.headless",
            "true",
            "--browser.gatherUsageStats",
            "false",
        ],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    agent_proc = None
    try:
        _wait_server(BASE, app_proc)
        OUT.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
            page.goto(BASE, wait_until="networkidle", timeout=120_000)
            page.wait_for_timeout(1500)
            for filename, tab_label in TABS.items():
                page.get_by_role("tab", name=tab_label).click()
                page.wait_for_timeout(800)
                if filename == "app-manual.png":
                    page.get_by_role("button", name="Calculer le risque").click()
                    page.wait_for_timeout(1200)
                page.screenshot(path=str(OUT / filename), full_page=True)
            page.goto(f"{BASE}/Gains_estimes", wait_until="networkidle", timeout=120_000)
            page.wait_for_timeout(1500)
            page.screenshot(path=str(OUT / "app-savings.png"), full_page=True)

            if not args.skip_agent:
                if agent_proc is None:
                    agent_proc = subprocess.Popen(
                        [
                            py,
                            "-m",
                            "streamlit",
                            "run",
                            str(ROOT / "agent" / "dashboard.py"),
                            "--server.port",
                            str(AGENT_PORT),
                            "--server.headless",
                            "true",
                        ],
                        cwd=str(ROOT),
                        env=env,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    _wait_server(AGENT_BASE, agent_proc)
                page.goto(AGENT_BASE, wait_until="networkidle", timeout=120_000)
                chat = page.locator("[data-testid='stChatInput'] textarea").first
                chat.fill("Quel est le shift au rang 1 ?")
                chat.press("Enter")
                page.wait_for_timeout(4000)
                page.screenshot(path=str(OUT / "agent-chat.png"), full_page=True)
            browser.close()
    finally:
        app_proc.terminate()
        app_proc.wait(timeout=10)
        if agent_proc is not None:
            agent_proc.terminate()
            agent_proc.wait(timeout=10)
    print(f"Wrote {len(TABS) + 2 - (1 if args.skip_agent else 0)} PNG(s) to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
"""Thin local Ollama client. No API key and no cloud endpoint."""

from __future__ import annotations

import os

import requests

DEFAULT_HOST = "http://localhost:11434"
DEFAULT_MODEL = "llama3.2"


class OllamaUnavailable(RuntimeError):
    """Raised when the local model cannot answer."""


def chat(messages: list[dict[str, str]], temperature: float = 0) -> str:
    """POST /api/chat. Temperature defaults to 0."""
    host = os.environ.get("OLLAMA_HOST", DEFAULT_HOST).rstrip("/")
    model = os.environ.get("OLLAMA_MODEL", DEFAULT_MODEL)
    timeout = float(os.environ.get("OLLAMA_TIMEOUT", "60"))
    try:
        response = requests.post(
            f"{host}/api/chat",
            json={
                "model": model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": temperature},
            },
            timeout=timeout,
        )
    except requests.RequestException as exc:
        raise OllamaUnavailable(
            f"Ollama is not running at {host}. Start it with: ollama serve"
        ) from exc
    if response.status_code != 200:
        raise OllamaUnavailable(f"Ollama returned HTTP {response.status_code} at {host}.")
    try:
        content = response.json().get("message", {}).get("content", "")
    except ValueError as exc:
        raise OllamaUnavailable("Ollama returned a response that is not JSON.") from exc
    if not isinstance(content, str) or not content.strip():
        raise OllamaUnavailable("Ollama returned an empty message.")
    return content

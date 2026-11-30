"""LLM providers. They route and phrase. They do not compute audit numbers.

Ollama is the default. NVIDIA is optional. ``none`` is rules mode.
"""

from __future__ import annotations

import os
import random
import time
from abc import ABC, abstractmethod
from pathlib import Path

import requests

import agent.llm as llm

DEFAULT_NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
RETRY_USER = 'Invalid JSON. Return only {"tool": "<name>", "args": {...}}.'
_RAW_CSV_MARKER = "sample_id,observation_date,segment,consumption_gap_pct"


class ProviderUnavailable(RuntimeError):
    """The selected language provider cannot answer."""


class LLMProvider(ABC):
    """Route a question and phrase a tool result. No numeric computation."""

    name = "provider"
    failure_label = "provider unavailable"
    http_429_count = 0

    @abstractmethod
    def route(self, messages: list[dict[str, str]]) -> str:
        """Return a routing completion. Temperature is 0."""

    @abstractmethod
    def phrase(self, messages: list[dict[str, str]]) -> str:
        """Return a phrasing completion."""


def load_env_file() -> None:
    """Load the repo ``.env`` without overriding the process environment.

    Tests skip this. Values are never printed.
    """
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return
    path = Path(__file__).resolve().parents[1] / ".env"
    if not path.is_file():
        return
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        if not key or key in os.environ:
            continue
        os.environ[key] = value.strip().strip('"').strip("'")


def normalize_provider_name(name: str | None = None) -> str:
    """Return ollama, nvidia, or none. Unset means ollama."""
    if name is None:
        selected = os.environ.get("LLM_PROVIDER", "")
    else:
        selected = name
    selected = selected.strip().lower()
    if selected == "":
        selected = "ollama"
    if selected not in {"ollama", "nvidia", "none"}:
        raise ValueError("LLM_PROVIDER must be ollama, nvidia, or none.")
    return selected


def nvidia_base_url() -> str:
    return os.environ.get("NVIDIA_BASE_URL", DEFAULT_NVIDIA_BASE_URL).strip().rstrip("/") or DEFAULT_NVIDIA_BASE_URL


def chat_completions_url() -> str:
    return nvidia_base_url() + "/chat/completions"


def models_url() -> str:
    """GET /v1/models. The default base already ends in /v1."""
    base = nvidia_base_url()
    if base.endswith("/v1"):
        return base + "/models"
    return base + "/v1/models"


def collapse_system(messages: list[dict[str, str]]) -> list[dict[str, str]]:
    """One system message, then the conversation. Retry instructions join the system text."""
    instructions: list[str] = []
    conversation: list[dict[str, str]] = []
    for message in messages:
        role = message.get("role", "user")
        content = message.get("content", "")
        if role == "system" or content == RETRY_USER:
            instructions.append(content)
            continue
        conversation.append({"role": role, "content": content})
    if len(instructions) == 1:
        system = instructions[0]
    else:
        system = "\n\n".join(part.strip() for part in instructions if part and part.strip())
    if not system:
        return conversation
    return [{"role": "system", "content": system}, *conversation]


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        value = float(raw)
    except ValueError as exc:
        raise ProviderUnavailable(f"{name} is not a number.") from exc
    if value <= 0:
        raise ProviderUnavailable(f"{name} must be positive.")
    return value


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ProviderUnavailable(f"{name} is not an integer.") from exc


def _timeout() -> float:
    return _env_float("NVIDIA_TIMEOUT", 60.0)


def _max_retries() -> int:
    value = _env_int("NVIDIA_MAX_RETRIES", 3)
    if value < 0:
        raise ProviderUnavailable("NVIDIA_MAX_RETRIES must be zero or more.")
    return value


def _api_key() -> str:
    key = os.environ.get("NVIDIA_API_KEY", "").strip()
    if not key:
        raise ProviderUnavailable("NVIDIA_API_KEY is not set.")
    return key


def _router_model() -> str:
    model = os.environ.get("NVIDIA_ROUTER_MODEL", "").strip()
    if not model:
        raise ProviderUnavailable("NVIDIA_ROUTER_MODEL is not set.")
    return model


def _phrase_model() -> str:
    model = os.environ.get("NVIDIA_PHRASE_MODEL", "").strip()
    if model:
        return model
    return _router_model()


def _auth_headers(key: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def _backoff_seconds(attempt: int) -> float:
    base = min(8.0, 0.5 * (2 ** attempt))
    return base + random.uniform(0.0, base * 0.25)


def _reject_raw_csv(messages: list[dict[str, str]]) -> None:
    blob = "\n".join(message.get("content", "") for message in messages)
    if _RAW_CSV_MARKER in blob:
        raise ProviderUnavailable("Refusing to send raw CSV content to NVIDIA.")


def _status_error(status: int) -> ProviderUnavailable | None:
    if status == 401:
        return ProviderUnavailable("NVIDIA refused the API key (HTTP 401).")
    if status == 403:
        return ProviderUnavailable("NVIDIA refused the request (HTTP 403).")
    if status == 404:
        return ProviderUnavailable("NVIDIA model or URL was not found (HTTP 404).")
    if status != 200:
        return ProviderUnavailable(f"NVIDIA returned HTTP {status}.")
    return None


def _message_content(payload: object) -> str:
    if not isinstance(payload, dict):
        raise ProviderUnavailable("NVIDIA returned JSON without a message.")
    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise ProviderUnavailable("NVIDIA returned JSON without a message.")
    message = choices[0].get("message")
    if not isinstance(message, dict):
        raise ProviderUnavailable("NVIDIA returned JSON without a message.")
    content = message.get("content")
    if not isinstance(content, str) or not content.strip():
        raise ProviderUnavailable("NVIDIA returned an empty message.")
    return content


def _read_json(response: requests.Response) -> object:
    try:
        return response.json()
    except ValueError:
        raise ProviderUnavailable("NVIDIA returned a response that is not JSON.") from None


class OllamaProvider(LLMProvider):
    """Local Ollama chat. Same call as before: temperature 0, unchanged message list."""

    name = "ollama"
    failure_label = "Ollama indisponible"

    def route(self, messages: list[dict[str, str]]) -> str:
        return self._chat(messages)

    def phrase(self, messages: list[dict[str, str]]) -> str:
        return self._chat(messages)

    def _chat(self, messages: list[dict[str, str]]) -> str:
        try:
            return llm.chat(messages, temperature=0)
        except llm.OllamaUnavailable:
            raise ProviderUnavailable(self.failure_label) from None


class NvidiaProvider(LLMProvider):
    """OpenAI-compatible NVIDIA chat via requests. Temperature 0. Not streaming."""

    name = "nvidia"
    failure_label = "NVIDIA indisponible"

    def __init__(self) -> None:
        self.http_429_count = 0

    def route(self, messages: list[dict[str, str]]) -> str:
        return self._complete(_router_model(), messages)

    def phrase(self, messages: list[dict[str, str]]) -> str:
        return self._complete(_phrase_model(), messages)

    def _complete(self, model: str, messages: list[dict[str, str]]) -> str:
        collapsed = collapse_system(messages)
        _reject_raw_csv(collapsed)
        body = {
            "model": model,
            "messages": collapsed,
            "temperature": 0,
            "stream": False,
        }
        return self._post(body)

    def _post(self, body: dict) -> str:
        key = _api_key()
        url = chat_completions_url()
        headers = _auth_headers(key)
        retries = _max_retries()
        timeout = _timeout()
        for attempt in range(retries + 1):
            try:
                response = requests.post(url, json=body, headers=headers, timeout=timeout)
            except requests.Timeout:
                raise ProviderUnavailable("NVIDIA request timed out.") from None
            except requests.RequestException:
                raise ProviderUnavailable("NVIDIA request failed.") from None
            if response.status_code == 429 and attempt < retries:
                self.http_429_count += 1
                time.sleep(_backoff_seconds(attempt))
                continue
            if response.status_code == 429:
                self.http_429_count += 1
                raise ProviderUnavailable("NVIDIA rate limit (HTTP 429).")
            error = _status_error(response.status_code)
            if error is not None:
                raise error
            return _message_content(_read_json(response))
        raise ProviderUnavailable("NVIDIA rate limit (HTTP 429).")


class NullProvider(LLMProvider):
    """Rules mode. No model call."""

    name = "rules"
    failure_label = "provider rules"

    def route(self, messages: list[dict[str, str]]) -> str:
        raise ProviderUnavailable(self.failure_label)

    def phrase(self, messages: list[dict[str, str]]) -> str:
        raise ProviderUnavailable(self.failure_label)


def build_providers(name: str | None = None) -> list[LLMProvider]:
    """nvidia falls back to ollama, then rules. ollama falls back to rules."""
    selected = normalize_provider_name(name)
    if selected == "none":
        return [NullProvider()]
    if selected == "nvidia":
        return [NvidiaProvider(), OllamaProvider(), NullProvider()]
    return [OllamaProvider(), NullProvider()]


def list_model_ids() -> list[str]:
    """GET /v1/models and return ids. The key is not included in errors."""
    key = _api_key()
    try:
        response = requests.get(models_url(), headers=_auth_headers(key), timeout=_timeout())
    except requests.Timeout:
        raise ProviderUnavailable("NVIDIA request timed out.") from None
    except requests.RequestException:
        raise ProviderUnavailable("NVIDIA request failed.") from None
    if response.status_code == 429:
        raise ProviderUnavailable("NVIDIA rate limit (HTTP 429).")
    error = _status_error(response.status_code)
    if error is not None:
        raise error
    payload = _read_json(response)
    data = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(data, list):
        raise ProviderUnavailable("NVIDIA returned JSON without model ids.")
    ids: list[str] = []
    for item in data:
        if isinstance(item, dict) and isinstance(item.get("id"), str) and item["id"].strip():
            ids.append(item["id"].strip())
    if not ids:
        raise ProviderUnavailable("NVIDIA returned JSON without model ids.")
    return ids

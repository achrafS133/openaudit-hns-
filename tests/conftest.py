"""Pytest must not open a socket. Provider tests mock requests."""

from __future__ import annotations

import socket

import pytest
import requests


@pytest.fixture(autouse=True)
def block_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def blocked(*args, **kwargs):
        raise RuntimeError("pytest must not open a socket")

    monkeypatch.setattr(socket, "create_connection", blocked)
    monkeypatch.setattr(requests.sessions.Session, "request", blocked)
    try:
        import urllib3.util.connection as connection

        monkeypatch.setattr(connection, "create_connection", blocked)
    except ImportError:
        pass

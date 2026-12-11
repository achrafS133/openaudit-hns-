"""Rapport Markdown: images resolve, no absolute local paths."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RAPPORT = ROOT / "docs" / "rapport" / "RAPPORT_OPENAUDIT.md"
IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
WIN_ABS = re.compile(r"[A-Za-z]:\\|/Users/|/home/")


def test_rapport_exists() -> None:
    assert RAPPORT.is_file()


def test_rapport_no_absolute_paths() -> None:
    text = RAPPORT.read_text(encoding="utf-8")
    assert not WIN_ABS.search(text)


@pytest.mark.parametrize(
    "rel",
    [
        p
        for p in IMG_RE.findall(RAPPORT.read_text(encoding="utf-8"))
        if not p.startswith("http")
    ],
)
def test_rapport_image_exists(rel: str) -> None:
    clean = rel.split("?")[0]
    path = (RAPPORT.parent / clean).resolve()
    assert path.is_file(), f"missing figure {clean}"
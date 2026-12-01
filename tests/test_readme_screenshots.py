"""README dashboard PNG assets exist and meet minimum width."""

from __future__ import annotations

import struct
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "docs" / "img"

SCREENSHOTS = (
    "app-ranking.png",
    "app-drivers.png",
    "app-capacity.png",
    "app-lines.png",
    "app-cv.png",
    "app-manual.png",
    "app-savings.png",
    "agent-chat.png",
)


def _png_width(path: Path) -> int:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    # IHDR chunk starts at byte 8; width is big-endian uint32 at offset 16
    return struct.unpack(">I", data[16:20])[0]


@pytest.mark.parametrize("name", SCREENSHOTS)
def test_screenshot_file(name: str) -> None:
    path = IMG / name
    assert path.is_file(), f"missing {path.relative_to(ROOT)}"
    assert path.stat().st_size > 10_000, f"{name} looks too small"
    width = _png_width(path)
    assert width >= 1000, f"{name} width {width} < 1000"
"""Check relative markdown links resolve under repo root."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(([^)#]+)(#[^)]*)?\)")

def check_file(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    for match in LINK.finditer(text):
        target = match.group(1).strip().split("?", 1)[0]
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        resolved = (path.parent / target).resolve()
        try:
            resolved.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(f"{path}: escapes repo {target}")
            continue
        if not resolved.exists():
            errors.append(f"{path}: missing {target}")
    return errors


def main() -> int:
    errors: list[str] = []
    for path in sorted(ROOT.rglob("*.md")):
        if ".venv" in path.parts:
            continue
        errors.extend(check_file(path))
    if errors:
        for line in errors:
            print(line, file=sys.stderr)
        return 1
    print(f"OK: {sum(1 for _ in ROOT.rglob('*.md'))} markdown files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
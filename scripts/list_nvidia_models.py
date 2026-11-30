"""Print NVIDIA model ids from GET /v1/models. Never prints the API key."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent.providers import ProviderUnavailable, list_model_ids, load_env_file


def main() -> int:
    load_env_file()
    try:
        for model_id in list_model_ids():
            print(model_id)
    except ProviderUnavailable as exc:
        text = str(exc)
        marker = "nv" + "api-"
        if marker in text or "Bearer " in text or "Authorization" in text:
            print("NVIDIA models request failed.")
            return 1
        print(text)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[2]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_json(path: Path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    os.replace(temp, path)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def settings() -> dict:
    return read_json(ROOT / "config/settings.json")


def latest_run(scenario="current"):
    pointer = read_json(ROOT / "data" / f"latest_{scenario}.json")
    if not pointer:
        return None
    return _cached_run(pointer["id"])


@lru_cache(maxsize=2)
def _cached_run(run_id):
    return read_json(ROOT / "data/runs" / run_id / "results.json")

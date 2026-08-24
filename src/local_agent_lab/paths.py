from __future__ import annotations

import os
from pathlib import Path

_PACKAGED_DEFAULT = (
    Path(__file__).resolve().parent / "data" / "scenarios" / "lookup-order.json"
)


def resolve_scenario_path(explicit: str | None = None) -> Path:
    if explicit:
        return Path(explicit)
    env = os.environ.get("SCENARIO_PATH")
    if env:
        return Path(env)
    cwd = Path.cwd() / "fixtures" / "scenarios" / "lookup-order.json"
    if cwd.is_file():
        return cwd
    return _PACKAGED_DEFAULT

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PACKAGED = REPO / "src" / "local_agent_lab" / "data" / "scenarios"
PUBLIC = REPO / "fixtures" / "scenarios"


def test_public_tapes_match_packaged_copies() -> None:
    public = {path.name: json.loads(path.read_text(encoding="utf-8")) for path in PUBLIC.glob("*.json")}
    packaged = {
        path.name: json.loads(path.read_text(encoding="utf-8")) for path in PACKAGED.glob("*.json")
    }
    assert public == packaged

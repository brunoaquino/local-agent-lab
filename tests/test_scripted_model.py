from __future__ import annotations

from pathlib import Path

import pytest

from local_agent_lab.scripted_model import ScriptedModel, load_scenario
from local_agent_lab.types import ModelExhausted, ScenarioFormatError

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "scenarios"


def test_tape_ignores_observation() -> None:
    scenario = load_scenario(FIXTURES / "lookup-order.json")
    model = ScriptedModel(scenario)
    first = model.next_turn({"ignored": True})
    second = model.next_turn({"still": "ignored"})
    third = model.next_turn(None)
    assert first.kind == "tool_call"
    assert first.name == "lookup_order"
    assert second.kind == "tool_call"
    assert second.name == "get_inventory"
    assert third.kind == "text"
    with pytest.raises(ModelExhausted):
        model.next_turn(None)


def test_invalid_kind_is_a_format_error(tmp_path: Path) -> None:
    path = tmp_path / "bad.json"
    path.write_text('{"name":"x","prompt":"p","turns":[{"kind":"chat"}]}', encoding="utf-8")
    with pytest.raises(ScenarioFormatError):
        load_scenario(path)

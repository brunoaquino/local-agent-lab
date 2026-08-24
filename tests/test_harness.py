from __future__ import annotations

from pathlib import Path

import pytest

from local_agent_lab.harness import run_lab
from local_agent_lab.scripted_model import load_scenario
from local_agent_lab.tools_api import ToolsAPI
from local_agent_lab.types import HttpStep, MaxStepsExceeded, ModelStep, Scenario, TextTurn, ToolCallTurn

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "scenarios"


def test_lookup_order_transcript_includes_http_evidence() -> None:
    scenario = load_scenario(FIXTURES / "lookup-order.json")
    with ToolsAPI() as api:
        transcript = run_lab(scenario, api.base_url)

    assert transcript.scenario == "lookup-order"
    http_steps = [step for step in transcript.steps if isinstance(step, HttpStep)]
    assert [step.path for step in http_steps] == ["/tools/lookup_order", "/tools/get_inventory"]
    assert http_steps[0].status == 200
    assert http_steps[0].body["status"] == "packed"
    assert http_steps[1].status == 200
    assert http_steps[1].body["on_hand"] == 7

    text_steps = [
        step
        for step in transcript.steps
        if isinstance(step, ModelStep) and step.kind == "text"
    ]
    assert text_steps[-1].text is not None
    assert "packed" in text_steps[-1].text


def test_unknown_tool_stays_in_the_transcript() -> None:
    scenario = load_scenario(FIXTURES / "unknown-tool.json")
    with ToolsAPI() as api:
        transcript = run_lab(scenario, api.base_url)

    http_steps = [step for step in transcript.steps if isinstance(step, HttpStep)]
    assert len(http_steps) == 1
    assert http_steps[0].status == 404
    assert http_steps[0].body == {"error": "unknown_tool", "name": "drop_table"}


def test_max_steps_is_a_hard_ceiling() -> None:
    scenario = Scenario(
        name="loop",
        prompt="keep calling",
        turns=(
            ToolCallTurn(kind="tool_call", name="lookup_order", arguments={"order_id": "ORD-1001"}),
            ToolCallTurn(kind="tool_call", name="lookup_order", arguments={"order_id": "ORD-1001"}),
            TextTurn(kind="text", text="done"),
        ),
    )
    with ToolsAPI() as api:
        with pytest.raises(MaxStepsExceeded):
            run_lab(scenario, api.base_url, max_steps=1)

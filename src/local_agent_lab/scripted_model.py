from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from local_agent_lab.types import (
    ModelExhausted,
    ModelTurn,
    Scenario,
    ScenarioFormatError,
    TextTurn,
    ToolCallTurn,
    assert_never,
)


def load_scenario(path: Path) -> Scenario:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ScenarioFormatError("scenario must be a JSON object")
    name = payload.get("name")
    prompt = payload.get("prompt")
    turns_raw = payload.get("turns")
    if not isinstance(name, str) or not name:
        raise ScenarioFormatError("scenario.name must be a non-empty string")
    if not isinstance(prompt, str):
        raise ScenarioFormatError("scenario.prompt must be a string")
    if not isinstance(turns_raw, list) or not turns_raw:
        raise ScenarioFormatError("scenario.turns must be a non-empty array")
    turns = tuple(_parse_turn(item, index) for index, item in enumerate(turns_raw))
    return Scenario(name=name, prompt=prompt, turns=turns)


def _parse_turn(item: object, index: int) -> ModelTurn:
    if not isinstance(item, dict):
        raise ScenarioFormatError(f"turns[{index}] must be an object")
    kind = item.get("kind")
    match kind:
        case "tool_call":
            name = item.get("name")
            arguments = item.get("arguments", {})
            call_id = item.get("call_id", f"call_{index + 1}")
            if not isinstance(name, str) or not name:
                raise ScenarioFormatError(f"turns[{index}].name must be a non-empty string")
            if not isinstance(arguments, dict):
                raise ScenarioFormatError(f"turns[{index}].arguments must be an object")
            if not isinstance(call_id, str) or not call_id:
                raise ScenarioFormatError(f"turns[{index}].call_id must be a non-empty string")
            return ToolCallTurn(
                kind="tool_call",
                name=name,
                arguments=arguments,
                call_id=call_id,
            )
        case "text":
            text = item.get("text")
            if not isinstance(text, str):
                raise ScenarioFormatError(f"turns[{index}].text must be a string")
            return TextTurn(kind="text", text=text)
        case _:
            raise ScenarioFormatError(f"turns[{index}].kind must be tool_call or text")


class ScriptedModel:
    """A tape of turns. It does not complete, score, or call a vendor."""

    def __init__(self, scenario: Scenario) -> None:
        self._turns = scenario.turns
        self._index = 0

    def next_turn(self, observation: Mapping[str, Any] | None = None) -> ModelTurn:
        del observation
        if self._index >= len(self._turns):
            raise ModelExhausted("scripted model has no remaining turns")
        turn = self._turns[self._index]
        self._index += 1
        match turn.kind:
            case "tool_call" | "text":
                return turn
            case _ as unreachable:
                return assert_never(unreachable)

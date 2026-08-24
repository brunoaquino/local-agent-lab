from __future__ import annotations

from typing import Any, Mapping

from local_agent_lab.http_tools import call_tool
from local_agent_lab.scripted_model import ScriptedModel
from local_agent_lab.types import (
    HttpStep,
    MaxStepsExceeded,
    ModelExhausted,
    ModelStep,
    Scenario,
    Transcript,
    TranscriptStep,
    assert_never,
)


def run_lab(
    scenario: Scenario,
    base_url: str,
    *,
    max_steps: int = 8,
    caller: Any = call_tool,
) -> Transcript:
    """Play a scripted tape against the fake tool HTTP API.

    This is a harness, not a runtime. There is no allowlist loop, no
    vendor adapter, and no retry. Those live in agent-tool-runtime.
    """
    model = ScriptedModel(scenario)
    steps: list[TranscriptStep] = []
    observation: Mapping[str, Any] | None = None

    for _ in range(max_steps):
        try:
            turn = model.next_turn(observation)
        except ModelExhausted:
            return Transcript(scenario=scenario.name, prompt=scenario.prompt, steps=tuple(steps))

        match turn.kind:
            case "tool_call":
                steps.append(
                    ModelStep(
                        type="model",
                        kind="tool_call",
                        name=turn.name,
                        arguments=dict(turn.arguments),
                        text=None,
                    )
                )
                http_step: HttpStep = caller(base_url, turn.name, turn.arguments)
                steps.append(http_step)
                observation = http_step.body
            case "text":
                steps.append(
                    ModelStep(
                        type="model",
                        kind="text",
                        name=None,
                        arguments=None,
                        text=turn.text,
                    )
                )
                return Transcript(
                    scenario=scenario.name,
                    prompt=scenario.prompt,
                    steps=tuple(steps),
                )
            case _ as unreachable:
                assert_never(unreachable)

    raise MaxStepsExceeded(f"lab stopped after {max_steps} steps")

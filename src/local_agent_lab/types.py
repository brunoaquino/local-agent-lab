from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal, Mapping, Never

TurnKind = Literal["tool_call", "text"]
StepType = Literal["model", "http"]


def assert_never(value: Never) -> Never:
    raise RuntimeError(f"unhandled variant: {value!r}")


@dataclass(frozen=True)
class ToolCallTurn:
    kind: Literal["tool_call"]
    name: str
    arguments: Mapping[str, Any]
    call_id: str = "call_1"


@dataclass(frozen=True)
class TextTurn:
    kind: Literal["text"]
    text: str


ModelTurn = ToolCallTurn | TextTurn


@dataclass(frozen=True)
class Scenario:
    name: str
    prompt: str
    turns: tuple[ModelTurn, ...]


@dataclass(frozen=True)
class ModelStep:
    type: Literal["model"]
    kind: TurnKind
    name: str | None
    arguments: Mapping[str, Any] | None
    text: str | None


@dataclass(frozen=True)
class HttpStep:
    type: Literal["http"]
    method: str
    path: str
    status: int
    body: Mapping[str, Any]


TranscriptStep = ModelStep | HttpStep


@dataclass(frozen=True)
class Transcript:
    scenario: str
    prompt: str
    steps: tuple[TranscriptStep, ...]


class ModelExhausted(RuntimeError):
    """The scripted tape has no remaining turns."""


class MaxStepsExceeded(RuntimeError):
    """The harness hit the step ceiling before the tape finished."""


class ScenarioFormatError(ValueError):
    """A scenario file is not a valid tape."""

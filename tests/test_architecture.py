from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "src" / "local_agent_lab"

FORBIDDEN_IMPORTS = (
    "langgraph",
    "langchain",
    "openai",
    "anthropic",
    "boto3",
    "botocore",
    "httpx",
    "requests",
)

FORBIDDEN_TYPES = (
    "class AgentLoop",
    "class ToolRegistry",
    "class OpenAICompatibleAdapter",
    "class BedrockConverseStub",
)


def _iter_source() -> list[Path]:
    return [path for path in ROOT.rglob("*.py") if path.name != "__pycache__"]


def test_lab_does_not_import_vendors_or_graphs() -> None:
    offenders: list[str] = []
    for path in _iter_source():
        text = path.read_text(encoding="utf-8")
        for needle in FORBIDDEN_IMPORTS:
            if f"import {needle}" in text or f"from {needle}" in text:
                offenders.append(f"{path.relative_to(ROOT)}:{needle}")
    assert offenders == []


def test_lab_is_not_a_runtime_clone() -> None:
    offenders: list[str] = []
    for path in _iter_source():
        text = path.read_text(encoding="utf-8")
        for needle in FORBIDDEN_TYPES:
            if needle in text:
                offenders.append(f"{path.relative_to(ROOT)}:{needle}")
    assert offenders == []


def test_package_uses_stdlib_http() -> None:
    tools_api = (ROOT / "tools_api.py").read_text(encoding="utf-8")
    http_tools = (ROOT / "http_tools.py").read_text(encoding="utf-8")
    assert "ThreadingHTTPServer" in tools_api
    assert "urllib.request" in http_tools
    assert "import fastapi" not in tools_api
    assert "import openai" not in http_tools

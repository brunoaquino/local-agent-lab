from __future__ import annotations

import json
from pathlib import Path

from local_agent_lab.__main__ import main

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "scenarios"


def test_cli_run_starts_in_process_server(capsys: object) -> None:
    code = main(["run", str(FIXTURES / "lookup-order.json")])
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert code == 0
    assert payload["scenario"] == "lookup-order"
    http = [step for step in payload["steps"] if step["type"] == "http"]
    assert http[0]["body"]["status"] == "packed"


def test_cli_run_against_injected_url(capsys: object) -> None:
    from local_agent_lab.tools_api import ToolsAPI

    with ToolsAPI() as api:
        code = main(
            [
                "run",
                str(FIXTURES / "unknown-tool.json"),
                "--tools-url",
                api.base_url,
            ]
        )
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert code == 0
    http = [step for step in payload["steps"] if step["type"] == "http"]
    assert http[0]["status"] == 404
    assert http[0]["body"]["error"] == "unknown_tool"

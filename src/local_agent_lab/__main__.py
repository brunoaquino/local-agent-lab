from __future__ import annotations

import argparse
import json
import os
from dataclasses import asdict
from pathlib import Path

from local_agent_lab.harness import run_lab
from local_agent_lab.paths import resolve_scenario_path
from local_agent_lab.scripted_model import load_scenario
from local_agent_lab.tools_api import ToolsAPI, serve_forever


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Local agent lab: scripted model against a fake tool HTTP API.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    serve = sub.add_parser("serve", help="Serve the fake tool HTTP API.")
    serve.add_argument("--host", default=os.environ.get("TOOLS_HOST", "0.0.0.0"))
    serve.add_argument("--port", type=int, default=int(os.environ.get("TOOLS_PORT", "8080")))

    run = sub.add_parser("run", help="Play a scenario against the fake tool API.")
    run.add_argument(
        "scenario",
        nargs="?",
        default=None,
        help="Path to a scenario JSON tape. Defaults to fixtures/scenarios/lookup-order.json.",
    )
    run.add_argument(
        "--tools-url",
        default=os.environ.get("TOOLS_BASE_URL", ""),
        help="Fake tool API base URL. Empty starts an in-process server.",
    )
    run.add_argument("--max-steps", type=int, default=8)

    args = parser.parse_args(argv)
    if args.command == "serve":
        serve_forever(host=args.host, port=args.port)
        return 0
    if args.command == "run":
        return _run_scenario(
            resolve_scenario_path(args.scenario),
            args.tools_url,
            args.max_steps,
        )
    raise SystemExit(f"unknown command: {args.command}")


def _run_scenario(path: Path, tools_url: str, max_steps: int) -> int:
    scenario = load_scenario(path)
    if tools_url:
        transcript = run_lab(scenario, tools_url, max_steps=max_steps)
    else:
        with ToolsAPI() as api:
            transcript = run_lab(scenario, api.base_url, max_steps=max_steps)
    print(json.dumps(asdict(transcript), indent=2, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

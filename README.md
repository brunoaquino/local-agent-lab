# local-agent-lab

A local agent lab is a harness you can start on one machine. Compose
(or a notebook) talks to a **fake tool HTTP API**. The model is a
scripted tape. No paid cloud LLM is required for the happy path.

Bruno Carvalho de Aquino — AI/Platform Engineer · DevOps · SRE

This repository is the lab. It complements
[`agent-tool-runtime`](https://github.com/brunoaquino/agent-tool-runtime)
(the in-process parse → allowlist → exec → observe loop). It does
**not** clone that runtime. If a number is not in a test, it is not a
number.

## The problem

A tool loop in a library still hides the host. A notebook that calls
OpenAI needs a key. A "local" demo that pulls Ollama first is not one
command. Recruiters and teammates cannot reproduce the walk.

The missing surface is HTTP and a tape:

| Failure mode | What it looks like | What this lab does |
|---|---|---|
| Happy path needs a bill | The README says `export OPENAI_API_KEY` | The model is `fixtures/scenarios/*.json` |
| Hidden host | Tools run in-process and never cross a socket | `POST /tools/{name}` is the contract |
| Unreproducible demo | Someone else's GPU, someone else's prompt | One command prints a transcript |
| Runtime clone | A second `AgentLoop` with a different folder name | The harness plays a tape. The loop stays next door |

A model in production is a distributed system. A lab is the smallest
system that still has an HTTP boundary.

## Constraints

- Python 3.11+. Zero runtime dependencies. Typed modules. stdlib HTTP.
- Tests start the fake API on an ephemeral port or call `dispatch`
  directly. CI blanks vendor keys. No secret is required for green.
- The scripted closing text is a fixture. The HTTP observation is the
  evidence. The tape does not "understand" the tool body.
- No invented success rate, latency, or dollar figure.

## Architecture

```mermaid
flowchart LR
  tape[Scenario tape] --> harness[Lab harness]
  harness -->|POST /tools/name| api[Fake tool HTTP API]
  api --> catalog[Fixture catalog]
  harness --> transcript[JSON transcript]
```

```
scenario.json
    │
    ▼
scripted model (tape)     tool_call → POST /tools/{name} → observe
    │                     text      → stop
    ▼
transcript                model steps + HTTP status/body
```

```python
from pathlib import Path

from local_agent_lab import ToolsAPI, load_scenario, run_lab

scenario = load_scenario(Path("fixtures/scenarios/lookup-order.json"))
with ToolsAPI() as api:
    transcript = run_lab(scenario, api.base_url)
# transcript.steps includes HTTP 200 for lookup_order and get_inventory
```

Short ADR: [`docs/adr/0001-lab-is-the-http-harness.md`](docs/adr/0001-lab-is-the-http-harness.md).

## Fake tool API

| Method | Path | Role |
|---|---|---|
| `GET` | `/health` | liveness |
| `GET` | `/tools` | catalog (`lookup_order`, `get_inventory`) |
| `POST` | `/tools/{name}` | execute against the fixture catalog |

Unknown names return `404 {"error":"unknown_tool"}`. Missing arguments
return `400 {"error":"invalid_arguments"}`. Missing fixture ids return
`404 {"error":"not_found"}`. The catalog is two rows on disk, not a
warehouse.

## One command

```bash
./scripts/run.sh
```

That script prefers Compose. Without Docker it runs the same module
with an in-process server:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m local_agent_lab run
```

Compose (tools API + harness, then exit):

```bash
docker compose up --build --abort-on-container-exit --exit-code-from lab
```

Notebook, same contract:

```bash
# start the API in another shell: python -m local_agent_lab serve
# or point at Compose: TOOLS_BASE_URL=http://127.0.0.1:18080
# then open notebooks/lab.ipynb and run the cells
```

The CLI uses `Fake` nothing from a vendor. `TOOLS_BASE_URL` empty
starts `ToolsAPI` in-process. Set the URL when Compose already holds
the socket.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

`pytest` covers the catalog, HTTP happy path, unknown tools, the
lookup-order transcript, the 404 tape, `max_steps`, and an architecture
gate: no `AgentLoop`, no vendor SDK, no LangGraph. CI runs the same
suite. No test calls a paid API.

Checked-in tapes: **2** scenarios (`lookup-order`, `unknown-tool`).
That count is the fixture list, not a quality claim.

## What is out of scope

- The tool-calling runtime and vendor adapters —
  [`agent-tool-runtime`](https://github.com/brunoaquino/agent-tool-runtime).
- LangGraph, queues, hybrid Ollama/Anthropic —
  [`langgraph-production-scaffold`](https://github.com/brunoaquino/langgraph-production-scaffold).
- MCP servers — [`mcp-server-reference`](https://github.com/brunoaquino/mcp-server-reference).
- Offline eval scores — [`agent-eval-harness`](https://github.com/brunoaquino/agent-eval-harness).
- A real order system, a paid LLM, or an Ollama pull on the happy path.

## What I would not do

- Clone `AgentLoop` so the portfolio shows two runtimes and no lab.
- Put `OPENAI_API_KEY` in Compose and call the walk "local".
- Require Ollama for the first green run. That is a download, not a lab.
- Publish a tool-success percentage from two fixture tapes.
- Pretend a fake HTTP catalog is MCP.

## License

Apache-2.0. Copyright 2026 Bruno Carvalho de Aquino.

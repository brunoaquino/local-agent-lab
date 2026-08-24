# ADR 0001 — The lab is the HTTP harness, not another runtime

- Status: accepted
- Date: 2026-08-24
- Author: Bruno Carvalho de Aquino

## Context

[`agent-tool-runtime`](https://github.com/brunoaquino/agent-tool-runtime)
is the in-process tool loop: parse, allowlist, execute, observe. It
opens no socket. Tests inject `FakeModel`. That is the correct place
for vendor adapters and a step ceiling.

A recruiter still cannot *run* that loop against something that looks
like a tool service. Notebooks hide the host. Paid LLM keys make the
happy path a bill. Ollama on the happy path makes "one command" depend
on a multi-gigabyte pull.

The missing piece is a lab: a fake tool HTTP API, a scripted model, and
one command that reproduces the walk on a laptop.

## Decision

1. The fake tool API is HTTP. `GET /health`, `GET /tools`,
   `POST /tools/{name}`. Unknown names and missing arguments return
   structured JSON. The catalog is a fixture, not a product.
2. The model is a tape in `fixtures/scenarios/*.json`. It does not
   complete, judge, or call a vendor. The HTTP observation is the
   evidence; the closing text is scripted on purpose.
3. The harness plays the tape against the API and prints a transcript.
   It is not `AgentLoop`. It has no allowlist, no adapter, no retry.
4. One command starts the lab. Compose is the container path. The same
   module starts an in-process server when `TOOLS_BASE_URL` is empty.
5. Tests and CI blank vendor keys. No secret is required for green.

## Consequences

- This repository complements the runtime. It does not replace it.
  Wire `agent-tool-runtime` when you need the loop. Use this repo when
  you need a reproducible HTTP surface.
- Adding Ollama or a paid completer to the happy path would break the
  "one command, no account" contract. That is a different profile.
- The scripted closing text is not a claim that the model "understood"
  the observation. Do not publish a success rate from this tape.
- MCP, LangGraph, and vendor lock-in stay in their own repositories.

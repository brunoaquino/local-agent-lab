#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"

if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  exec docker compose up --build --abort-on-container-exit --exit-code-from lab
fi

if [[ -x .venv/bin/python ]]; then
  exec .venv/bin/python -m local_agent_lab run
fi

exec python3 -m local_agent_lab run

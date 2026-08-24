from __future__ import annotations

import json
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from local_agent_lab.types import HttpStep


def call_tool(
    base_url: str,
    name: str,
    arguments: Mapping[str, Any],
    *,
    timeout: float = 5.0,
) -> HttpStep:
    path = f"/tools/{name}"
    url = base_url.rstrip("/") + path
    payload = json.dumps(dict(arguments)).encode("utf-8")
    request = Request(
        url,
        data=payload,
        method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            status = int(response.status)
            body = _read_object(response.read())
    except HTTPError as exc:
        status = int(exc.code)
        body = _read_object(exc.read())
    except URLError as exc:
        return HttpStep(
            type="http",
            method="POST",
            path=path,
            status=0,
            body={"error": "transport_failed", "detail": str(exc.reason)},
        )
    return HttpStep(type="http", method="POST", path=path, status=status, body=body)


def _read_object(raw: bytes) -> dict[str, Any]:
    if not raw:
        return {}
    try:
        payload = json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError:
        return {"error": "invalid_json", "raw": raw.decode("utf-8", errors="replace")}
    if not isinstance(payload, dict):
        return {"error": "invalid_json", "detail": "response was not an object"}
    return payload

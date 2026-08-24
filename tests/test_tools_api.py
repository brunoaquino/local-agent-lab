from __future__ import annotations

import json
from urllib.request import Request, urlopen

from local_agent_lab.tools_api import ToolsAPI


def test_health_and_catalog_over_http() -> None:
    with ToolsAPI() as api:
        with urlopen(api.base_url + "/health", timeout=2) as response:
            health = json.loads(response.read())
            assert response.status == 200
        assert health == {"status": "ok"}

        with urlopen(api.base_url + "/tools", timeout=2) as response:
            catalog = json.loads(response.read())
        names = {item["name"] for item in catalog["tools"]}
        assert names == {"lookup_order", "get_inventory"}


def test_post_lookup_order_over_http() -> None:
    with ToolsAPI() as api:
        request = Request(
            api.base_url + "/tools/lookup_order",
            data=b'{"order_id":"ORD-1001"}',
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request, timeout=2) as response:
            body = json.loads(response.read())
            assert response.status == 200
        assert body["status"] == "packed"


def test_unknown_tool_over_http() -> None:
    with ToolsAPI() as api:
        request = Request(
            api.base_url + "/tools/drop_table",
            data=b'{"table":"orders"}',
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        try:
            urlopen(request, timeout=2)
            raise AssertionError("expected HTTP 404")
        except Exception as exc:
            from urllib.error import HTTPError

            assert isinstance(exc, HTTPError)
            assert exc.code == 404
            assert json.loads(exc.read())["error"] == "unknown_tool"

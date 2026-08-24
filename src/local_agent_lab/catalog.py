from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal, Mapping

from local_agent_lab.types import assert_never

KnownTool = Literal["lookup_order", "get_inventory"]

_CATALOG_PATH = Path(__file__).resolve().parent / "data" / "catalog.json"


def load_catalog(path: Path | None = None) -> dict[str, Any]:
    target = path or _CATALOG_PATH
    payload = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("catalog must be a JSON object")
    return payload


def tool_specs() -> list[dict[str, Any]]:
    return [
        {
            "name": "lookup_order",
            "description": "Look up a fixture order by id.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
            },
        },
        {
            "name": "get_inventory",
            "description": "Look up fixture on-hand stock by SKU.",
            "parameters": {
                "type": "object",
                "properties": {"sku": {"type": "string"}},
                "required": ["sku"],
            },
        },
    ]


def dispatch(
    name: str,
    arguments: Mapping[str, Any],
    catalog: Mapping[str, Any] | None = None,
) -> tuple[int, dict[str, Any]]:
    data = catalog if catalog is not None else load_catalog()
    match name:
        case "lookup_order" | "get_inventory":
            return _dispatch_known(name, arguments, data)
        case _:
            return 404, {"error": "unknown_tool", "name": name}


def _dispatch_known(
    name: KnownTool,
    arguments: Mapping[str, Any],
    catalog: Mapping[str, Any],
) -> tuple[int, dict[str, Any]]:
    match name:
        case "lookup_order":
            return _lookup_order(arguments, catalog)
        case "get_inventory":
            return _get_inventory(arguments, catalog)
        case _ as unreachable:
            return assert_never(unreachable)


def _lookup_order(
    arguments: Mapping[str, Any],
    catalog: Mapping[str, Any],
) -> tuple[int, dict[str, Any]]:
    order_id = arguments.get("order_id")
    if not isinstance(order_id, str) or not order_id:
        return 400, {"error": "invalid_arguments", "field": "order_id"}
    orders = catalog.get("orders", {})
    if not isinstance(orders, Mapping) or order_id not in orders:
        return 404, {"error": "not_found", "order_id": order_id}
    row = orders[order_id]
    if not isinstance(row, Mapping):
        return 500, {"error": "catalog_corrupt", "order_id": order_id}
    return 200, dict(row)


def _get_inventory(
    arguments: Mapping[str, Any],
    catalog: Mapping[str, Any],
) -> tuple[int, dict[str, Any]]:
    sku = arguments.get("sku")
    if not isinstance(sku, str) or not sku:
        return 400, {"error": "invalid_arguments", "field": "sku"}
    inventory = catalog.get("inventory", {})
    if not isinstance(inventory, Mapping) or sku not in inventory:
        return 404, {"error": "not_found", "sku": sku}
    row = inventory[sku]
    if not isinstance(row, Mapping):
        return 500, {"error": "catalog_corrupt", "sku": sku}
    return 200, dict(row)

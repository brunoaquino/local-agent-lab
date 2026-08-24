from __future__ import annotations

from local_agent_lab.catalog import dispatch, load_catalog, tool_specs


def test_catalog_contains_the_fixture_order() -> None:
    catalog = load_catalog()
    assert catalog["orders"]["ORD-1001"]["status"] == "packed"
    assert catalog["inventory"]["SKU-42"]["on_hand"] == 7


def test_tool_specs_list_both_fixture_tools() -> None:
    names = {item["name"] for item in tool_specs()}
    assert names == {"lookup_order", "get_inventory"}


def test_lookup_order_happy_path() -> None:
    status, body = dispatch("lookup_order", {"order_id": "ORD-1001"})
    assert status == 200
    assert body["status"] == "packed"
    assert body["warehouse"] == "goiania-01"


def test_lookup_order_missing_id() -> None:
    status, body = dispatch("lookup_order", {})
    assert status == 400
    assert body["error"] == "invalid_arguments"


def test_lookup_order_unknown_id() -> None:
    status, body = dispatch("lookup_order", {"order_id": "ORD-9999"})
    assert status == 404
    assert body["error"] == "not_found"


def test_unknown_tool_is_structured() -> None:
    status, body = dispatch("drop_table", {"table": "orders"})
    assert status == 404
    assert body == {"error": "unknown_tool", "name": "drop_table"}


def test_get_inventory_happy_path() -> None:
    status, body = dispatch("get_inventory", {"sku": "SKU-42"})
    assert status == 200
    assert body["on_hand"] == 7
    assert body["bin"] == "A-12"

from typing import Literal

import pytest
from solution import page_result, tool_from_function


def check_stock(product_id: str, branch_id: str, quantity: int = 1, include_nearby: bool = False):
    """Check whether a branch has a product in stock,
    and how many units it holds.

    product_id: the id from search_products, such as "P-0042".
    branch_id: the branch code, such as "DSM-03".
    """


def search_products(query: str, form: Literal["tablet", "syrup", "cream"], tags: list[str], max_price: float = 50000.0):
    """Search the pharmacy catalogue by name or symptom."""


def test_schema_from_a_function():
    tool = tool_from_function(check_stock)
    assert tool["name"] == "check_stock"
    assert tool["description"] == "Check whether a branch has a product in stock, and how many units it holds."
    assert tool["parameters"] == {
        "type": "object",
        "properties": {
            "product_id": {"type": "string", "description": 'the id from search_products, such as "P-0042".'},
            "branch_id": {"type": "string", "description": 'the branch code, such as "DSM-03".'},
            "quantity": {"type": "integer", "default": 1},
            "include_nearby": {"type": "boolean", "default": False},
        },
        "required": ["product_id", "branch_id"],
        "additionalProperties": False,
    }


def test_enums_lists_and_numbers():
    props = tool_from_function(search_products)["parameters"]["properties"]
    assert props["form"] == {"type": "string", "enum": ["tablet", "syrup", "cream"]}
    assert props["tags"] == {"type": "array", "items": {"type": "string"}}
    assert props["max_price"] == {"type": "number", "default": 50000.0}


def test_bad_tools_are_refused():
    def getStock(product_id: str):
        """Check whether a branch has a product in stock."""

    def stock(product_id: str):
        """Stock."""

    def no_doc(product_id: str):
        pass

    def no_hint(product_id):
        """Check whether a branch has a product in stock."""

    def odd_type(when: dict):
        """Check whether a branch has a product in stock."""

    for fn in (getStock, stock, no_doc, no_hint, odd_type):
        with pytest.raises(ValueError):
            tool_from_function(fn)


ROWS = [{"id": f"P-{i:04d}", "name": f"Product {i}", "price": 100 * i, "supplier": "X"} for i in range(1, 46)]


def test_first_and_middle_pages():
    r = page_result(ROWS, fields=["id", "price"])
    assert r["total"] == 45 and r["page"] == 1 and len(r["items"]) == 20
    assert r["items"][0] == {"id": "P-0001", "price": 100}
    assert r["note"] == "showing 1-20 of 45; ask with page=2"
    assert page_result(ROWS, page=2)["note"] == "showing 21-40 of 45; ask with page=3"


def test_last_and_empty_pages():
    r = page_result(ROWS, page=3)
    assert r["note"] == "showing 41-45 of 45" and r["items"][-1]["id"] == "P-0045"
    assert page_result(ROWS, page=4)["note"] == "no results on page 4 of 45"
    assert page_result([], page=1) == {"items": [], "total": 0, "page": 1, "note": "no results on page 1 of 0"}
    with pytest.raises(ValueError):
        page_result(ROWS, page=0)
    with pytest.raises(ValueError):
        page_result(ROWS, page_size=0)

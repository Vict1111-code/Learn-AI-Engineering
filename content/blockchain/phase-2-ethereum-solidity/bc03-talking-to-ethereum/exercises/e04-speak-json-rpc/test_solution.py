import json

import pytest
from solution import RpcError, parse_quantity, quantity, request, result


@pytest.mark.parametrize("n, text", [(0, "0x0"), (1, "0x1"), (26_400_000, "0x192d500"), (2**256 - 1, "0x" + "f" * 64)])
def test_quantities(n, text):
    assert quantity(n) == text and parse_quantity(text) == n


@pytest.mark.parametrize("bad", [-1, 1.0, "5", True, None])
def test_no_quantity(bad):
    with pytest.raises(ValueError):
        quantity(bad)


@pytest.mark.parametrize("bad", ["0x", "0x01", "0x00", "192d580", "0X1f", "0x1G", "0x1F", "", 26, " 0x1"])
def test_strict_parsing(bad):
    with pytest.raises(ValueError):
        parse_quantity(bad)


def test_a_request():
    r = json.loads(request(7, "eth_getBlockByNumber", "finalized", False))
    assert r == {"jsonrpc": "2.0", "id": 7, "method": "eth_getBlockByNumber", "params": ["finalized", False]}
    assert json.loads(request(1, "eth_chainId"))["params"] == []


def test_a_result():
    assert result('{"jsonrpc": "2.0", "id": 7, "result": "0x1"}', 7) == "0x1"


def test_null_is_a_real_answer():
    assert result('{"jsonrpc": "2.0", "id": 3, "result": null}', 3) is None


def test_an_error_from_the_node():
    with pytest.raises(RpcError) as e:
        result('{"jsonrpc": "2.0", "id": 4, "error": {"code": -32005, "message": "query exceeds the maximum block range"}}', 4)
    assert e.value.code == -32005 and "range" in e.value.message


@pytest.mark.parametrize("text", ['{"jsonrpc": "2.0", "id": 8, "result": "0x1"}', '{"jsonrpc": "2.0", "id": 7}', "<html>502 Bad Gateway</html>", "[]"])
def test_answers_that_cannot_be_used(text):
    with pytest.raises(ValueError):
        result(text, 7)

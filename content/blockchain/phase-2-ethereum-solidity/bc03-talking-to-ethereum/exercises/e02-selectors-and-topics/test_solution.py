import hashlib

import pytest
from solution import canonical, keccak256, selector, topic


@pytest.mark.parametrize("raw, clean", [
    ("transfer(address to, uint amount)", "transfer(address,uint256)"),
    ("decimals()", "decimals()"),
    (" balanceOf( address owner ) ", "balanceOf(address)"),
    ("Transfer(address indexed from, address indexed to, uint256 value)", "Transfer(address,address,uint256)"),
    ("set(int x, bytes32 y, bool z)", "set(int256,bytes32,bool)"),
])
def test_canonical(raw, clean):
    assert canonical(raw) == clean


@pytest.mark.parametrize("sig, want", [
    ("transfer(address,uint256)", "0xa9059cbb"), ("balanceOf(address)", "0x70a08231"), ("decimals()", "0x313ce567"),
    ("approve(address,uint256)", "0x095ea7b3"), ("transferFrom(address,address,uint256)", "0x23b872dd"),
    ("totalSupply()", "0x18160ddd"), ("transfer(address to, uint amount)", "0xa9059cbb"),
])
def test_selectors_everybody_agrees_on(sig, want):
    assert selector(sig) == want


def test_the_transfer_topic():
    assert topic("Transfer(address indexed from, address indexed to, uint256 value)") == "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"


def test_the_approval_topic():
    assert topic("Approval(address,address,uint256)") == "0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925"


def test_keccak_is_not_sha3():
    assert keccak256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
    assert hashlib.sha3_256(b"").hexdigest() != keccak256(b"").hex()


def test_shapes():
    assert len(selector("x()")) == 10 and len(topic("X()")) == 66

import copy

import pytest
from solution import judge, replace_key

OLD, KEY, NEW = "00" * 32, "aa" * 32, "bb" * 32
REGISTRY = {
    "keys": [{"key": OLD, "from": "2024-01-01", "until": "2024-12-31", "status": "ended"}, {"key": KEY, "from": "2025-01-01", "until": "", "status": "active"}],
    "issued": {"BSA-1": "11" * 32, "BSA-2": "22" * 32, "BSA-7": "77" * 32},
    "cancelled": ["BSA-7"],
}
STOLEN = {
    "keys": [REGISTRY["keys"][0], {"key": KEY, "from": "2025-01-01", "until": "2025-06-17", "status": "stolen"}, {"key": NEW, "from": "2025-06-17", "until": "", "status": "active"}],
    "issued": REGISTRY["issued"], "cancelled": REGISTRY["cancelled"],
}


def cert(n=1, issued="2025-03-01", key=KEY, sha256=None):
    return {"id": f"BSA-{n}", "issued": issued, "sha256": sha256 or f"{n}{n}" * 32, "key": key}


def test_the_new_registry():
    assert replace_key(REGISTRY, KEY, NEW, "2025-06-17") == STOLEN


def test_the_old_registry_is_not_touched():
    before = copy.deepcopy(REGISTRY)
    result = replace_key(REGISTRY, KEY, NEW, "2025-06-17")
    result["issued"]["BSA-9"] = "x"
    assert REGISTRY == before


@pytest.mark.parametrize("stolen, new", [("ff" * 32, NEW), (OLD, NEW), (KEY, KEY), (KEY, OLD)])
def test_what_cannot_be_right(stolen, new):
    with pytest.raises(ValueError):
        replace_key(REGISTRY, stolen, new, "2025-06-17")


def test_a_stolen_key_cannot_be_stolen_again():
    with pytest.raises(ValueError):
        replace_key(STOLEN, KEY, "cc" * 32, "2025-07-01")


def test_before_the_theft():
    assert judge(cert(1), REGISTRY) == "good"
    assert judge(cert(3), REGISTRY) == "good"           # an active key does not need the list
    assert judge(cert(1, key="ff" * 32), REGISTRY) == "unknown key"
    assert judge(cert(7), REGISTRY) == "cancelled"


def test_the_honest_graduates_are_safe():
    assert judge(cert(1), STOLEN) == judge(cert(2), STOLEN) == "good"


def test_the_thief_with_an_old_date():
    assert judge(cert(3), STOLEN) == "not on the list"


def test_the_thief_with_the_id_of_ada():
    assert judge(cert(1, sha256="99" * 32), STOLEN) == "not on the list"


def test_cancelled_comes_before_the_list():
    assert judge(cert(7, sha256="99" * 32), STOLEN) == "cancelled"


@pytest.mark.parametrize("issued, answer", [("2023-12-31", "wrong time"), ("2024-01-01", "good"), ("2024-12-31", "good"), ("2025-01-01", "wrong time")])
def test_first_and_last_day(issued, answer):
    assert judge(cert(3, issued=issued, key=OLD), REGISTRY) == answer


def test_the_new_key_works_from_the_same_day():
    assert judge(cert(3, issued="2025-06-17", key=NEW), STOLEN) == "good"
    assert judge(cert(3, issued="2025-06-16", key=NEW), STOLEN) == "wrong time"

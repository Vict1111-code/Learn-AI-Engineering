import pytest
from solution import BudgetError, build_context


def part(name, tokens, priority, stable=False, **extra):
    return {"name": name, "tokens": tokens, "priority": priority, "stable": stable, **extra}


PARTS = [
    part("tools", 900, 0, True),
    part("system", 600, 0, True),
    part("policy", 3000, 1, True, shrink_to=1200),
    part("notes", 150, 1),
    part("call_7", 200, 2, group="t7"),
    part("result_7", 1800, 2, group="t7"),
    part("old_chat", 2500, 3, shrink_to=400),
    part("examples", 700, 4, True),
    part("question", 60, 0),
]


def test_everything_fits():
    r = build_context(PARTS, budget=12000, reserve=1000)
    assert r["order"] == ["tools", "system", "policy", "examples", "notes", "call_7", "result_7", "old_chat", "question"]
    assert r["used"] == 9910 and r["dropped"] == [] and r["shrunk"] == []


def test_priorities_shrinking_and_groups():
    r = build_context(PARTS, budget=8500, reserve=1000)
    # required 1560; policy 3000 -> 4560; notes 150 -> 4710; group 2000 -> 6710; old_chat 2500 no, 400 yes -> 7110; examples no
    assert r["used"] == 7110
    assert r["shrunk"] == ["old_chat"] and r["dropped"] == ["examples"]
    assert r["order"] == ["tools", "system", "policy", "notes", "call_7", "result_7", "old_chat", "question"]


def test_group_is_all_or_nothing():
    r = build_context(PARTS, budget=6000, reserve=1000)
    # required 1560; policy 3000 -> 4560; notes -> 4710; group 2000 no; old_chat 400 -> 5110? no (space 5000); examples no
    assert "call_7" in r["dropped"] and "result_7" in r["dropped"]
    assert r["dropped"] == ["call_7", "result_7", "old_chat", "examples"] and r["used"] == 4710


def test_shrink_when_whole_does_not_fit_and_later_parts_still_considered():
    r = build_context(PARTS, budget=5000, reserve=1000)
    # required 1560; policy 3000 no -> 1200 -> 2760; notes -> 2910; group no; old_chat 400 -> 3310; examples 700 -> 4010? no (4000)
    assert r["shrunk"] == ["policy", "old_chat"] and r["used"] == 3310
    assert r["dropped"] == ["call_7", "result_7", "examples"]
    tiny = build_context([part("sys", 100, 0, True), part("big", 900, 1), part("small", 50, 2)], 600, 100)
    assert tiny["order"] == ["sys", "small"] and tiny["dropped"] == ["big"]


def test_required_parts_must_fit():
    with pytest.raises(BudgetError) as e:
        build_context(PARTS, budget=2000, reserve=1000)
    assert "tools" in str(e.value) and "question" in str(e.value)


def test_order_ignores_priority():
    parts = [part("q", 10, 0), part("doc", 50, 2, True), part("sys", 20, 0, True), part("hist", 30, 1)]
    assert build_context(parts, 200, 0)["order"] == ["doc", "sys", "q", "hist"]


def test_grouped_parts_are_never_shrunk():
    parts = [part("sys", 100, 0, True), part("a", 300, 1, group="g", shrink_to=10), part("b", 300, 1, group="g")]
    r = build_context(parts, 500, 0)
    assert r["dropped"] == ["a", "b"] and r["shrunk"] == []

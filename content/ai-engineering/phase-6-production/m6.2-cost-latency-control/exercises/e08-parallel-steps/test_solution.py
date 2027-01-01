import pytest

from solution import critical_path, first_token_ms, schedule, sequential_ms, total_ms

# One chat request at Kora, in milliseconds
CHAT = {
    "auth":       {"ms": 20,   "after": []},
    "moderation": {"ms": 180,  "after": ["auth"]},
    "embed":      {"ms": 90,   "after": ["auth"]},
    "customer":   {"ms": 120,  "after": ["auth"]},
    "search":     {"ms": 60,   "after": ["embed"]},
    "model":      {"ms": 4200, "after": ["moderation", "search", "customer"]},
    "save":       {"ms": 40,   "after": ["model"]},
}


def test_earliest_start_of_every_step():
    assert schedule(CHAT) == {"auth": 0, "moderation": 20, "embed": 20, "customer": 20,
                              "search": 110, "model": 200, "save": 4400}


def test_parallel_beats_one_after_another():
    assert sequential_ms(CHAT) == 4710
    assert total_ms(CHAT) == 4440


def test_the_critical_path():
    assert critical_path(CHAT) == ["auth", "moderation", "model", "save"]


def test_first_token_with_streaming():
    assert first_token_ms(CHAT, "model", ttft_ms=600) == 800


def test_ties_are_broken_by_name():
    steps = {"b": {"ms": 5, "after": []}, "a": {"ms": 5, "after": []}, "c": {"ms": 1, "after": ["a", "b"]}}
    assert critical_path(steps) == ["a", "c"]
    assert total_ms(steps) == 6
    assert total_ms({}) == 0 and critical_path({}) == []


def test_broken_plans_are_refused():
    with pytest.raises(ValueError):
        schedule({"a": {"ms": 1, "after": ["b"]}, "b": {"ms": 1, "after": ["a"]}})
    with pytest.raises(ValueError):
        schedule({"a": {"ms": 1, "after": ["ghost"]}})

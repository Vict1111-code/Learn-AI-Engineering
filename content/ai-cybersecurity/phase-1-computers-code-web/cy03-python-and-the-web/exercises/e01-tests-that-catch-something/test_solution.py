import inspect

import pytest
import solution


def right(password, username):
    if len(password) < 15:
        return "too short"
    if username and username.lower() in password.lower():
        return "contains the username"
    return None


def edge(password, username):
    return "too short" if len(password) <= 15 else right(password, username)


def old_limit(password, username):
    if len(password) < 12:
        return "too short"
    return "contains the username" if username and username.lower() in password.lower() else None


def capitals(password, username):
    if len(password) < 15:
        return "too short"
    return "contains the username" if username and username in password else None


def no_username_check(password, username):
    return "too short" if len(password) < 15 else None


def empty_username(password, username):
    if len(password) < 15:
        return "too short"
    return "contains the username" if username.lower() in password.lower() else None


def wrong_order(password, username):
    if username and username.lower() in password.lower():
        return "contains the username"
    return "too short" if len(password) < 15 else None


WRONG = {
    "a password of exactly 15 characters is refused": edge,
    "a password of 12 to 14 characters is accepted": old_limit,
    "capital letters hide the username": capitals,
    "the username is never looked at": no_username_check,
    "an empty username blocks everybody": empty_username,
    "the order of the two rules is changed": wrong_order,
}
TESTS = [f for name, f in inspect.getmembers(solution, inspect.isfunction) if name.startswith("test_")]


def failures(check):
    failed = []
    for t in TESTS:
        try:
            t(check)
        except AssertionError:
            failed.append(t.__name__)
    return failed


def test_there_are_at_least_five():
    assert len(TESTS) >= 5, f"you have {len(TESTS)}"


def test_all_pass_for_the_correct_version():
    assert failures(right) == [], "these tests expect something that is not in the rules"


@pytest.mark.parametrize("mistake", WRONG)
def test_a_wrong_version_is_caught(mistake):
    assert failures(WRONG[mistake]), f"No test of yours noticed this mistake: {mistake}"

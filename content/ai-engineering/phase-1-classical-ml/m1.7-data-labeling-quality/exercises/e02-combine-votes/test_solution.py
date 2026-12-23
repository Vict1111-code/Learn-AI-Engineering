import random

import pytest
from solution import majority_vote, weighted_vote, worker_accuracy

VOTES = [("g1", "ann", "rust"), ("g1", "ben", "rust"), ("g1", "cat", "healthy"),
         ("g2", "ann", "healthy"), ("g2", "ben", "rust"), ("g2", "cat", "rust"),
         ("p1", "ann", "rust"), ("p1", "ben", "healthy"), ("p1", "cat", "healthy"),
         ("p2", "ann", "rust"), ("p2", "dan", "healthy")]
GOLD = {"g1": "rust", "g2": "healthy"}


def test_worker_accuracy_uses_gold_only_and_smooths():
    acc = worker_accuracy(VOTES, GOLD)
    assert acc == {"ann": pytest.approx(3 / 4), "ben": pytest.approx(2 / 4), "cat": pytest.approx(1 / 4), "dan": 0.5}
    assert worker_accuracy(VOTES, GOLD, smoothing=0)["ann"] == 1.0


def test_majority_and_ties():
    m = majority_vote(VOTES)
    assert m["p1"] == "healthy" and m["g1"] == "rust"
    assert m["p2"] is None


def test_weights_can_overrule_the_majority():
    acc = worker_accuracy(VOTES, GOLD)
    w = weighted_vote(VOTES, acc)
    assert w["p1"] == "rust"          # ann is reliable, the other two are not
    assert w["p2"] == "rust"


def test_no_reliable_voter_means_no_label():
    assert weighted_vote([("x", "cat", "rust"), ("x", "dan", "rust")], {"cat": 0.2, "dan": 0.5}) == {"x": None}


def test_margin_sends_close_calls_to_an_expert():
    votes = [("x", "a", "rust"), ("x", "b", "healthy")]
    acc = {"a": 0.9, "b": 0.7}
    assert weighted_vote(votes, acc, min_margin=0.1) == {"x": "rust"}
    assert weighted_vote(votes, acc, min_margin=0.3) == {"x": None}
    assert weighted_vote([("x", "a", "rust")], acc, min_margin=0.3) == {"x": "rust"}


def test_weighting_beats_majority_when_some_workers_guess():
    r = random.Random(0)
    truth = {i: r.choice("AB") for i in range(600)}
    skill = {"w1": 0.95, "w2": 0.9, "w3": 0.5, "w4": 0.5, "w5": 0.5}
    votes = [(i, w, t if r.random() < p else "AB"[t == "A"]) for i, t in truth.items() for w, p in skill.items()]
    gold = {i: truth[i] for i in range(100)}
    rest = range(100, 600)
    score = lambda labels: sum(labels[i] == truth[i] for i in rest) / len(rest)
    assert score(weighted_vote(votes, worker_accuracy(votes, gold))) > score(majority_vote(votes)) + 0.05

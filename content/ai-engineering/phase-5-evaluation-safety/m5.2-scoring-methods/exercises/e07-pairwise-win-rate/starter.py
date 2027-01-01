import random


def counts(verdicts):
    """How many "A", "B" and "tie" verdicts."""
    raise NotImplementedError


def win_rate(verdicts):
    """B's win rate, a tie counting half, rounded to 4 places."""
    raise NotImplementedError


def bootstrap_interval(verdicts, rounds=1000, seed=0):
    """(low, high) of a 95% bootstrap interval for B's win rate."""
    raise NotImplementedError


def decide(verdicts, rounds=1000, seed=0):
    """"B better", "A better" or "no clear winner"."""
    return "B better"

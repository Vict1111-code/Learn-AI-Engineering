import numpy as np


def all_pairs(ratings, min_gap=1):
    """Every (question, chosen, rejected) whose scores differ by at least min_gap."""
    raise NotImplementedError


def best_against_worst(ratings, min_gap=1):
    raise NotImplementedError


def reward_accuracy(policy_good, policy_bad, ref_good, ref_bad):
    raise NotImplementedError


def chosen_fell(policy_good, ref_good):
    raise NotImplementedError

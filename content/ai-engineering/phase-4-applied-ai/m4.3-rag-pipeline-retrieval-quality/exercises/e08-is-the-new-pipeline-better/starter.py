import numpy as np


def reciprocal_rank(ranking, relevant):
    return 1.0 if ranking and ranking[0] in relevant else 0.0


def paired_scores(golden, run_a, run_b):
    raise NotImplementedError


def compare(pairs):
    raise NotImplementedError


def bootstrap_interval(pairs, n_boot=2000, seed=0, level=0.95):
    raise NotImplementedError


def verdict(low, high):
    return "B is better"

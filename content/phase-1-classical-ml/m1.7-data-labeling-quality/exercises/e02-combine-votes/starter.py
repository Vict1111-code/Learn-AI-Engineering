from collections import defaultdict


def worker_accuracy(votes, gold, smoothing=1.0):
    raise NotImplementedError


def majority_vote(votes):
    raise NotImplementedError


def weighted_vote(votes, accuracy, min_margin=0.0):
    raise NotImplementedError

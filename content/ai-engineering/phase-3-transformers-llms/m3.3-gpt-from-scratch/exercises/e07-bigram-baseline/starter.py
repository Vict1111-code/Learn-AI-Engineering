import math

import numpy as np


def bigram_counts(tokens, vocab):
    raise NotImplementedError


def bigram_probs(counts, alpha=1.0):
    raise NotImplementedError


def bigram_loss(probs, tokens):
    raise NotImplementedError


def greedy_continue(probs, start, n):
    raise NotImplementedError

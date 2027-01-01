import math

import numpy as np


def log_loss(y_true, y_pred, eps=1e-15):
    raise NotImplementedError


def next_token_loss(probs, targets, ignore=-1, eps=1e-15):
    raise NotImplementedError


def perplexity(loss):
    raise NotImplementedError


def uniform_loss(vocab):
    raise NotImplementedError


def first_loss_ok(loss, vocab, tolerance=0.05):
    return True

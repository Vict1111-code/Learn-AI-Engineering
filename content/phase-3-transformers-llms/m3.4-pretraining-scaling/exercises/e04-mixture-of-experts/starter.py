import math

import numpy as np


def route(scores, k):
    raise NotImplementedError


def moe_forward(x, router, w1, w2, k):
    raise NotImplementedError


def balance_loss(scores, chosen):
    raise NotImplementedError


def dropped_share(chosen, E, capacity_factor):
    raise NotImplementedError


def parameter_counts(shared, per_expert, E, k):
    raise NotImplementedError

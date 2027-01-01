import math

import numpy as np


def standard_error(p, n):
    raise NotImplementedError


def interval(p, n, z=1.96):
    raise NotImplementedError


def bootstrap_interval(results, n_boot=2000, seed=0, level=0.95):
    raise NotImplementedError


def tied_with_leader(scores, n):
    raise NotImplementedError


def questions_needed(p, half_width, z=1.96):
    raise NotImplementedError

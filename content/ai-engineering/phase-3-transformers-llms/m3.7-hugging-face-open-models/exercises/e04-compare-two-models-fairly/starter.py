import math

import numpy as np


def accuracy(results):
    raise NotImplementedError


def paired_counts(a, b):
    raise NotImplementedError


def sign_test_p(only_a, only_b):
    raise NotImplementedError


def bootstrap_interval(a, b, n=10000, seed=0, level=0.95):
    raise NotImplementedError

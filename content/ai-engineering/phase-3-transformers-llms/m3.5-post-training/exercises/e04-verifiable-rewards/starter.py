import math
from fractions import Fraction


def extract_answer(text):
    raise NotImplementedError


def to_number(s):
    raise NotImplementedError


def correct(text, truth):
    raise NotImplementedError


def well_formed(text):
    raise NotImplementedError


def reward(text, truth):
    raise NotImplementedError


def group_advantages(rewards, eps=1e-6):
    raise NotImplementedError


def pass_at_k(n, c, k):
    raise NotImplementedError

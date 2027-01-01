import string
from collections import Counter


def normalize(text):
    raise NotImplementedError


def exact_match(prediction, truths):
    raise NotImplementedError


def token_f1(prediction, truth):
    raise NotImplementedError


def score(predictions, truths):
    raise NotImplementedError

import re


def flags(text):
    raise NotImplementedError


def is_suspicious(text, min_flags=1):
    raise NotImplementedError


def evaluate(samples, min_flags=1):
    raise NotImplementedError

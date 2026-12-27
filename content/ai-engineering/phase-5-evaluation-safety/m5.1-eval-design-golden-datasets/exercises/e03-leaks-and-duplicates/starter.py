import re


def normalise(text):
    raise NotImplementedError


def shingles(text, k=3):
    raise NotImplementedError


def jaccard(a, b, k=3):
    raise NotImplementedError


def find_leaks(test, seen, threshold=0.8, k=3):
    raise NotImplementedError


def dedupe(cases, threshold=0.8, k=3):
    raise NotImplementedError

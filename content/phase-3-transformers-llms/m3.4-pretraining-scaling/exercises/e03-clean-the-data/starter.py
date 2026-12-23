import hashlib


def normalize(text):
    raise NotImplementedError


def exact_duplicates(docs):
    raise NotImplementedError


def shingles(text, n=5):
    raise NotImplementedError


def jaccard(a, b):
    raise NotImplementedError


def minhash(shingle_set, k=64):
    raise NotImplementedError


def similarity(a, b):
    raise NotImplementedError


def near_duplicates(docs, threshold=0.7, k=64):
    raise NotImplementedError


def looks_like_prose(text):
    raise NotImplementedError

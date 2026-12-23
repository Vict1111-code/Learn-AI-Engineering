import numpy as np


def tokenize(text):
    raise NotImplementedError


def build_vocab(tokens, min_count):
    raise NotImplementedError


def encode(tokens, vocab):
    raise NotImplementedError


def skipgram_pairs(ids, window):
    raise NotImplementedError


def negative_distribution(counts):
    raise NotImplementedError

import numpy as np


def preprocess(text, stop_words):
    return text.split()


def build_vocabulary(token_lists, max_features):
    raise NotImplementedError


def count_matrix(token_lists, vocabulary):
    raise NotImplementedError


def search(query, docs, stop_words, vocabulary, k):
    raise NotImplementedError

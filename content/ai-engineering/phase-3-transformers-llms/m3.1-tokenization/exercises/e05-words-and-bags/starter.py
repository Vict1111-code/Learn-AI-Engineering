import re
from collections import Counter

import numpy as np


def word_tokens(text, lower=True):
    raise NotImplementedError


def build_vocab(texts, max_words):
    raise NotImplementedError


def encode_words(text, vocab):
    raise NotImplementedError


def unknown_rate(texts, vocab):
    raise NotImplementedError


def bag_of_words(texts, vocab):
    raise NotImplementedError

import re
from collections import Counter


def words(text):
    raise NotImplementedError


def stopword_share(text, stopwords):
    raise NotImplementedError


def duplicate_line_share(text):
    raise NotImplementedError


def top_bigram_share(text):
    raise NotImplementedError


def check(text, stopwords, min_words=50, min_stopwords=0.05, max_duplicate_lines=0.3, max_top_bigram=0.2):
    return True, []

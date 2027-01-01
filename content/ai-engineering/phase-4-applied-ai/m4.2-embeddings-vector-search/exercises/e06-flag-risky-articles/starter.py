import re

import numpy as np


def sentence_vector(text, word_vectors):
    raise NotImplementedError


def split_sentences(text):
    return [text]


def cosine(a, b):
    raise NotImplementedError


def article_score(article, companies, keywords, word_vectors):
    return (0.0, None)


def flag_articles(articles, companies, keywords, word_vectors, top_n, threshold):
    return []

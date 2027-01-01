import string
import unicodedata


def strip_punctuation(text):
    raise NotImplementedError


def strip_marks(text):
    raise NotImplementedError


def classic_clean(text, stopwords):
    raise NotImplementedError


def collisions(words, clean):
    raise NotImplementedError


def broken_round_trips(texts, encode, decode):
    raise NotImplementedError

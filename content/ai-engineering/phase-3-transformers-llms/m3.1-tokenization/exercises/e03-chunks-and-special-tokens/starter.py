import re

# a word with an optional space in front | digits | other visible characters | white space
SPLIT = re.compile(r" ?[^\W\d_]+| ?\d+| ?(?:[^\w\s]|_)+|\s+(?!\S)|\s+")


def chunks(text):
    raise NotImplementedError


def train(text, vocab_size):
    raise NotImplementedError


class Tokenizer:
    def __init__(self, merges, special=()):
        raise NotImplementedError

    def encode(self, text):
        raise NotImplementedError

    def encode_trusted(self, text):
        raise NotImplementedError

    def decode(self, ids):
        raise NotImplementedError

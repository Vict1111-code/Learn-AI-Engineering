def to_ids(text):
    raise NotImplementedError


def from_ids(ids):
    raise NotImplementedError


def bytes_per_character(text):
    raise NotImplementedError


def pair_counts(ids, counts=None):
    raise NotImplementedError


def merge(ids, pair, new):
    raise NotImplementedError


def top_pair(counts):
    raise NotImplementedError

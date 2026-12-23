import codecs


class StreamDecoder:
    def __init__(self, vocab):
        raise NotImplementedError

    def push(self, token):
        raise NotImplementedError

    def finish(self):
        raise NotImplementedError


def truncate(ids, vocab, limit):
    raise NotImplementedError


def price(tokens_in, tokens_out, in_per_million, out_per_million):
    raise NotImplementedError


def fit_history(messages, count, limit):
    raise NotImplementedError

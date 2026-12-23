import codecs


class StreamDecoder:
    def __init__(self, vocab):
        self.vocab, self._decoder = vocab, codecs.getincrementaldecoder("utf-8")(errors="replace")

    def push(self, token):
        return self._decoder.decode(self.vocab[token])

    def finish(self):
        return self._decoder.decode(b"", final=True)


def truncate(ids, vocab, limit):
    ids = list(ids[:limit])
    while ids:
        try:
            b"".join(vocab[i] for i in ids).decode("utf-8")
            return ids
        except UnicodeDecodeError:
            ids.pop()
    return ids


def price(tokens_in, tokens_out, in_per_million, out_per_million):
    return (tokens_in * in_per_million + tokens_out * out_per_million) / 1_000_000


def fit_history(messages, count, limit):
    room = limit - sum(count(m) for m in messages if m["role"] == "system")
    others = [i for i, m in enumerate(messages) if m["role"] != "system"]
    kept = set()
    for i in reversed(others):
        room -= count(messages[i])
        if room < 0:
            break
        kept.add(i)
    if (others and not kept) or (not others and room < 0):
        raise ValueError("the system messages and the newest message do not fit into the limit")
    return [m for i, m in enumerate(messages) if m["role"] == "system" or i in kept]

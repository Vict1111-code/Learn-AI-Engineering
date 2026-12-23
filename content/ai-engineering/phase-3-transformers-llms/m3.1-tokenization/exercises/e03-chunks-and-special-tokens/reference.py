import re
from collections import Counter

# a word with an optional space in front | digits | other visible characters | white space
SPLIT = re.compile(r" ?[^\W\d_]+| ?\d+| ?(?:[^\w\s]|_)+|\s+(?!\S)|\s+")


def chunks(text):
    return SPLIT.findall(text)


def _merge(ids, pair, new):
    out, i = [], 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pair:
            out.append(new)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out


def train(text, vocab_size):
    words = [[list(c.encode("utf-8")), n] for c, n in Counter(chunks(text)).items()]
    merges = []
    while len(merges) < vocab_size - 256:
        counts = Counter()
        for ids, n in words:
            for pair in zip(ids, ids[1:]):
                counts[pair] += n
        if not counts:
            break
        best = min(counts, key=lambda p: (-counts[p], p))
        if counts[best] < 2:
            break
        for word in words:
            word[0] = _merge(word[0], best, 256 + len(merges))
        merges.append(best)
    return merges


class Tokenizer:
    def __init__(self, merges, special=()):
        self.rank = {pair: i for i, pair in enumerate(merges)}
        self.vocab = {i: bytes([i]) for i in range(256)}
        for i, (a, b) in enumerate(merges):
            self.vocab[256 + i] = self.vocab[a] + self.vocab[b]
        self.special = {s: len(self.vocab) + i for i, s in enumerate(special)}
        self.names = {i: s for s, i in self.special.items()}
        self.size = len(self.vocab) + len(self.special)
        longest_first = sorted(self.special, key=len, reverse=True)
        self._special_re = re.compile("(" + "|".join(map(re.escape, longest_first)) + ")") if special else None

    def _chunk(self, chunk):
        ids = list(chunk.encode("utf-8"))
        while len(ids) > 1:
            best = min(zip(ids, ids[1:]), key=lambda p: self.rank.get(p, float("inf")))
            if best not in self.rank:
                break
            ids = _merge(ids, best, 256 + self.rank[best])
        return ids

    def encode(self, text):
        found = self._special_re and self._special_re.search(text)
        if found:
            raise ValueError(f"the text contains the special token {found[0]!r}")
        return [i for c in chunks(text) for i in self._chunk(c)]

    def encode_trusted(self, text):
        if not self._special_re:
            return self.encode(text)
        ids = []
        for part in self._special_re.split(text):
            ids.extend([self.special[part]] if part in self.special else self.encode(part))
        return ids

    def decode(self, ids):
        return b"".join(self.names[i].encode("utf-8") if i in self.names else self.vocab[i] for i in ids).decode("utf-8", errors="replace")

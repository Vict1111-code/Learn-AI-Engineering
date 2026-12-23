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
    if vocab_size < 256:
        raise ValueError("the vocabulary needs room for the 256 bytes")
    ids, merges = list(text.encode("utf-8")), []
    while len(merges) < vocab_size - 256:
        counts = {}
        for pair in zip(ids, ids[1:]):
            counts[pair] = counts.get(pair, 0) + 1
        if not counts:
            break
        best = min(counts, key=lambda p: (-counts[p], p))
        if counts[best] < 2:
            break
        ids = _merge(ids, best, 256 + len(merges))
        merges.append(best)
    return merges


def build_vocab(merges):
    vocab = {i: bytes([i]) for i in range(256)}
    for i, (a, b) in enumerate(merges):
        vocab[256 + i] = vocab[a] + vocab[b]
    return vocab


def encode(text, merges):
    ids, rank = list(text.encode("utf-8")), {pair: i for i, pair in enumerate(merges)}
    while len(ids) > 1:
        best = min(zip(ids, ids[1:]), key=lambda p: rank.get(p, float("inf")))
        if best not in rank:
            break
        ids = _merge(ids, best, 256 + rank[best])
    return ids


def decode(ids, merges):
    vocab = build_vocab(merges)
    unknown = [i for i in ids if i not in vocab]
    if unknown:
        raise ValueError(f"unknown token number {unknown[0]}")
    return b"".join(vocab[i] for i in ids).decode("utf-8", errors="replace")

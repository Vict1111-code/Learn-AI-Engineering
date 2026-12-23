def to_ids(text):
    return list(text.encode("utf-8"))


def from_ids(ids):
    return bytes(ids).decode("utf-8", errors="replace")


def bytes_per_character(text):
    return len(text.encode("utf-8")) / len(text) if text else 0.0


def pair_counts(ids, counts=None):
    counts = {} if counts is None else counts
    for pair in zip(ids, ids[1:]):
        counts[pair] = counts.get(pair, 0) + 1
    return counts


def merge(ids, pair, new):
    out, i = [], 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pair:
            out.append(new)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out


def top_pair(counts):
    if not counts:
        raise ValueError("there are no pairs left")
    return min(counts, key=lambda p: (-counts[p], p))

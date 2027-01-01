def greedy_tokenize(word, vocab):
    longest = max((len(v) for v in vocab), default=1)
    pieces, i = [], 0
    while i < len(word):
        for size in range(min(longest, len(word) - i), 0, -1):
            piece = word[i:i + size]
            if size == 1 or piece in vocab:
                pieces.append(piece)
                i += size
                break
    return pieces


def tokenize_text(text, vocab):
    return [p for w in text.split() for p in greedy_tokenize(w, vocab)]


def _words(texts):
    return [w for t in texts for w in t.split()]


def fertility(texts, vocab):
    words = _words(texts)
    if not words:
        return 0.0
    return sum(len(greedy_tokenize(w, vocab)) for w in words) / len(words)


def whole_word_share(texts, vocab):
    words = _words(texts)
    if not words:
        return 0.0
    return sum(1 for w in words if len(greedy_tokenize(w, vocab)) == 1) / len(words)


def fewest_pieces(word, vocab):
    best = [0] + [None] * len(word)
    for j in range(1, len(word) + 1):
        for i in range(j):
            if best[i] is not None and (j - i == 1 or word[i:j] in vocab):
                if best[j] is None or best[i] + 1 < best[j]:
                    best[j] = best[i] + 1
    return best[len(word)]

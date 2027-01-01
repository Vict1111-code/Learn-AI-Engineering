import re

PRONOUNS = {"it", "that", "this", "they", "them"}


def expand_abbreviations(query, table):
    def swap(m):
        word = m.group(0)
        meaning = table.get(word.lower())
        return f"{word} ({meaning})" if meaning else word
    return re.sub(r"[A-Za-z0-9]+", swap, query)


def is_follow_up(message):
    m = message.strip().lower()
    if m.startswith("and ") or m.startswith("what about "):
        return True
    return any(w in PRONOUNS for w in re.findall(r"[a-z]+", m))


def standalone_query(history, message, rewrite):
    if not history or not is_follow_up(message):
        return message
    prompt = ("Rewrite the last message as one standalone search question.\n"
              f"Earlier question: {history[-1]}\nLast message: {message}")
    reply = (rewrite(prompt) or "").strip()
    if not reply or len(reply) > 200:
        return message
    return reply


def fuse(rankings, k, c=60):
    scores = {}
    for ranking in rankings:
        seen = set()
        rank = 0
        for doc in ranking:
            rank += 1
            if doc in seen:
                continue
            seen.add(doc)
            scores[doc] = scores.get(doc, 0.0) + 1.0 / (c + rank)
    return [d for d, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]


def multi_query_search(variants, search, k, per_query=10):
    unique, seen = [], set()
    for v in variants:
        key = v.strip().lower()
        if key not in seen:
            seen.add(key)
            unique.append(v)
    lists = [search(v, per_query) for v in unique]
    return fuse(lists, k), len(unique)

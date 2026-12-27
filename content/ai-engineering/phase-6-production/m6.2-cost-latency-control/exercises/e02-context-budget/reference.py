import math


def count_tokens(text):
    return math.ceil(len(text.split()) * 4 / 3)


def fit_context(system, history, chunks, question, budget, reserve_output, min_recent=2):
    limit = budget - reserve_output
    used = count_tokens(system) + count_tokens(question)
    if used > limit:
        raise ValueError("system prompt and question do not fit")
    newest_first = list(range(len(history) - 1, -1, -1))
    keep = set()

    def try_add(cost):
        nonlocal used
        if used + cost <= limit:
            used += cost
            return True
        return False

    for i in newest_first[:min_recent]:
        if try_add(count_tokens(history[i])):
            keep.add(i)
    chosen = []
    for text, _ in sorted(chunks, key=lambda c: -c[1]):
        if try_add(count_tokens(text)):
            chosen.append(text)
    for i in newest_first[min_recent:]:
        if try_add(count_tokens(history[i])):
            keep.add(i)
    return {"system": system, "history": [history[i] for i in sorted(keep)], "chunks": chosen,
            "question": question, "tokens": used}

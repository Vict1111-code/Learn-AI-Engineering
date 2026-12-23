def count(items):
    """How many times does each item appear?"""
    counts = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1
    return counts


def biggest_first(pair):
    item, number = pair
    return (-number, item)


def rank(counts, top=10):
    """Pairs (item, number), the biggest number first."""
    return sorted(counts.items(), key=biggest_first)[:top]

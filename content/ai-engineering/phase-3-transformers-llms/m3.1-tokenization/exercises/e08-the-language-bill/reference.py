def ratios(counts, base="en"):
    ref = counts[base]
    if ref == 0:
        raise ValueError("the base language has no tokens")
    return {lang: n / ref for lang, n in counts.items()}


def monthly_bill(counts, requests, price_per_million):
    return {lang: n * requests * price_per_million / 1_000_000 for lang, n in counts.items()}


def copies_that_fit(counts, context, reserve):
    if reserve >= context:
        raise ValueError("the reserve leaves no room")
    room = context - reserve
    return {lang: room // n for lang, n in counts.items()}


def reduction(before, after):
    return {lang: round(100 * (before[lang] - after[lang]) / before[lang], 1) for lang in before if lang in after}


def failed_targets(before, after, targets):
    saved = reduction(before, after)
    return sorted(lang for lang, goal in targets.items() if lang not in saved or saved[lang] < goal)

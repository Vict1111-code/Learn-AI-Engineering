def count_table(labels, categories):
    if not labels:
        raise ValueError("no items")
    raters = len(labels[0])
    if raters < 2:
        raise ValueError("need at least two labellers")
    table = []
    for item in labels:
        if len(item) != raters:
            raise ValueError("every item needs the same number of labels")
        row = [0] * len(categories)
        for lab in item:
            if lab not in categories:
                raise ValueError(f"unknown label {lab!r}")
            row[categories.index(lab)] += 1
        table.append(row)
    return table


def fleiss_kappa(labels, categories):
    table = count_table(labels, categories)
    n_items, raters = len(table), sum(table[0])
    p_item = [(sum(c * c for c in row) - raters) / (raters * (raters - 1)) for row in table]
    p_bar = sum(p_item) / n_items
    p_cat = [sum(row[j] for row in table) / (n_items * raters) for j in range(len(categories))]
    p_e = sum(p * p for p in p_cat)
    if p_e == 1:
        return 1.0
    return round((p_bar - p_e) / (1 - p_e), 4)


def majority(labels):
    out = []
    for item in labels:
        best = max(set(item), key=lambda lab: (item.count(lab), str(lab)))
        out.append(best if item.count(best) * 2 > len(item) else None)
    return out


def no_majority(ids, labels):
    return [i for i, m in zip(ids, majority(labels)) if m is None]

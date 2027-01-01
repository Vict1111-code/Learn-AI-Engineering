def words(text):
    clean = "".join(ch if ("a" <= ch <= "z" or ch.isdigit() or ch == "'") else " " for ch in text.lower())
    return clean.split()


def align(reference, hypothesis):
    r, h = words(reference), words(hypothesis)
    n, m = len(r), len(h)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sub = d[i - 1][j - 1] + (r[i - 1] != h[j - 1])
            d[i][j] = min(sub, d[i - 1][j] + 1, d[i][j - 1] + 1)
    i, j, s, de, ins = n, m, 0, 0, 0
    while i > 0 or j > 0:
        if i > 0 and j > 0 and d[i][j] == d[i - 1][j - 1] + (r[i - 1] != h[j - 1]):
            s += r[i - 1] != h[j - 1]
            i, j = i - 1, j - 1
        elif i > 0 and d[i][j] == d[i - 1][j] + 1:
            de += 1
            i -= 1
        else:
            ins += 1
            j -= 1
    return {"substitutions": s, "deletions": de, "insertions": ins, "errors": s + de + ins, "ref_words": n}


def wer(reference, hypothesis):
    a = align(reference, hypothesis)
    if a["ref_words"] == 0:
        return 0.0 if not words(hypothesis) else 1.0
    return round(a["errors"] / a["ref_words"], 3)


def keyword_misses(reference, hypothesis, keywords):
    r, h = words(reference), words(hypothesis)
    out = []
    for k in keywords:
        w = words(k)
        if w and r.count(w[0]) > h.count(w[0]):
            out.append(k)
    return out

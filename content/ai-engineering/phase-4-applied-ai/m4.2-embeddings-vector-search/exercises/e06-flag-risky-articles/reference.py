import re

import numpy as np


def sentence_vector(text, word_vectors):
    known = [word_vectors[w] for w in re.findall(r"[a-z]+", text.lower()) if w in word_vectors]
    if not known:
        return None
    return np.mean(np.array(known, dtype=np.float64), axis=0)


def split_sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def cosine(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def article_score(article, companies, keywords, word_vectors):
    kvecs = [v for v in (sentence_vector(k, word_vectors) for k in keywords) if v is not None]
    names = [c.lower() for c in companies]
    best = (0.0, None)
    for s in split_sentences(article["headline"]) + split_sentences(article["body"]):
        low = s.lower()
        if not any(n in low for n in names):
            continue
        v = sentence_vector(s, word_vectors)
        if v is None or not kvecs:
            continue
        score = max(cosine(v, k) for k in kvecs)
        if best[1] is None or score > best[0]:
            best = (score, s)
    return best


def flag_articles(articles, companies, keywords, word_vectors, top_n, threshold):
    rows = []
    for a in articles:
        score, sentence = article_score(a, companies, keywords, word_vectors)
        if sentence is not None and score >= threshold:
            rows.append((score, a["id"], sentence))
    rows.sort(key=lambda r: (-r[0], r[1]))
    return [{"id": i, "score": round(s, 4), "sentence": sent} for s, i, sent in rows[:top_n]]

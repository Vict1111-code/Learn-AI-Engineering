import re

STOP = {"the", "a", "an", "to", "of", "and", "or", "is", "are", "can", "be", "in", "for", "it", "your", "you",
        "up", "on", "with", "we", "our", "will", "this", "that", "at", "by", "from", "if", "as", "do", "does"}


def content_words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def support(sentence, passages_text):
    w = content_words(sentence)
    if not w:
        return 1.0
    pool = set().union(*(content_words(t) for t in passages_text)) if passages_text else set()
    return len(w & pool) / len(w)


def faithfulness(result, texts, threshold=0.6):
    cits = result.get("citations") or []
    if not cits:
        return None
    good = sum(1 for sentence, ids in cits if ids and support(sentence, [texts[i] for i in ids]) >= threshold)
    return good / len(cits)


def context_recall(row, result):
    if not row["answerable"]:
        return None
    sent = set(result.get("sent") or [])
    return sum(1 for r in row["relevant"] if r in sent) / len(row["relevant"])


def _avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def report(golden, results, texts, threshold=0.6):
    by_q = {r["qid"]: r for r in results}
    empty = lambda q: {"qid": q, "sent": [], "answer": "", "refused": True, "citations": []}
    rows = [(g, by_q.get(g["qid"], empty(g["qid"]))) for g in golden]
    ans = [(g, r) for g, r in rows if g["answerable"]]
    una = [(g, r) for g, r in rows if not g["answerable"]]
    faith = {g["qid"]: faithfulness(r, texts, threshold) for g, r in rows}
    return {
        "context_recall": _avg(context_recall(g, r) for g, r in ans),
        "faithfulness": _avg(faith.values()),
        "refusal_rate_unanswerable": sum(r["refused"] for _, r in una) / len(una) if una else None,
        "false_refusal_rate": sum(r["refused"] for _, r in ans) / len(ans) if ans else None,
        "missing_context": sorted(g["qid"] for g, r in ans if context_recall(g, r) == 0),
        "unfaithful": sorted(q for q, f in faith.items() if f is not None and f < 1.0),
    }

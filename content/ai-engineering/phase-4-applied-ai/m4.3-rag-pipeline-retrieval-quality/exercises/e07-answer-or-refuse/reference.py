import re

REFUSAL = "I could not find this in the scheme rules."


def split_answer(text):
    out = []
    for s in re.split(r"(?<=[.!?])\s+", text.strip()):
        if s:
            out.append((s, [int(n) for n in re.findall(r"\[(\d+)\]", s)]))
    return out


def _refusal(calls, dropped=0):
    return {"answer": REFUSAL, "sources": [], "refused": True, "dropped": dropped, "model_calls": calls}


def answer(question, retrieve, model, min_score=0.5, max_passages=3):
    passages = [p for p, score in retrieve(question) if score >= min_score][:max_passages]
    if not passages:
        return _refusal(0)
    system = ("Answer only from the numbered sources. Cite every sentence with its source number, like [1]. "
              f"If the sources do not contain the answer, reply exactly: {REFUSAL}")
    listing = "\n".join(f"[{i}] {p['text']}" for i, p in enumerate(passages, 1))
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": f"{listing}\n\nQuestion: {question}"}]
    reply = model(messages).strip()
    if reply == REFUSAL:
        return _refusal(1)
    kept, dropped, sources = [], 0, []
    for sentence, cites in split_answer(reply):
        if cites and all(1 <= n <= len(passages) for n in cites):
            kept.append(sentence)
            for n in cites:
                if passages[n - 1]["id"] not in sources:
                    sources.append(passages[n - 1]["id"])
        else:
            dropped += 1
    if not kept:
        return _refusal(1, dropped)
    return {"answer": " ".join(kept), "sources": sources, "refused": False, "dropped": dropped, "model_calls": 1}

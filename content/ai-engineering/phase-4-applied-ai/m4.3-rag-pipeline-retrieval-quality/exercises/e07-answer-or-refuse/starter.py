REFUSAL = "I could not find this in the scheme rules."


def split_answer(text):
    return [(text, [])]


def answer(question, retrieve, model, min_score=0.5, max_passages=3):
    hits = retrieve(question)
    reply = model([{"role": "user", "content": question}])
    return {"answer": reply, "sources": [p["id"] for p, _ in hits], "refused": False, "dropped": 0, "model_calls": 1}

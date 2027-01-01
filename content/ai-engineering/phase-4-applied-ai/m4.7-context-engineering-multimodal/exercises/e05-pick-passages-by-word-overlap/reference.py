STOP_WORDS = {"a", "an", "the", "is", "are", "was", "of", "to", "in", "on", "for", "and", "or", "my", "i",
              "it", "what", "how", "do", "does", "can", "if", "be", "by", "with"}


def bag_of_words(text):
    clean = "".join(ch if ("a" <= ch <= "z" or ch.isdigit()) else " " for ch in text.lower())
    bag = {}
    for word in clean.split():
        if word not in STOP_WORDS:
            bag[word] = bag.get(word, 0) + 1
    return bag


def overlap(question, passage):
    return len(set(bag_of_words(question)) & set(bag_of_words(passage)))


def pick(question, passages, budget):
    scored = [(overlap(question, p["text"]), i, p) for i, p in enumerate(passages)]
    ranked = sorted(scored, key=lambda x: (-x[0], x[1]))
    kept, left = set(), budget
    for score, i, p in ranked:
        if score == 0:
            break
        if p["tokens"] <= left:
            kept.add(i)
            left -= p["tokens"]
    return [p["id"] for i, p in enumerate(passages) if i in kept]


def build_prompt(question, passages, budget):
    ids = set(pick(question, passages, budget))
    lines = []
    for p in passages:
        if p["id"] in ids:
            lines += [f'<document id="{p["id"]}">', p["text"], "</document>"]
    lines.append("Question: " + question)
    return "\n".join(lines)

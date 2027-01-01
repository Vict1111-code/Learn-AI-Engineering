STOP_WORDS = {"a", "an", "the", "is", "are", "was", "of", "to", "in", "on", "for", "and", "or", "my", "i",
              "it", "what", "how", "do", "does", "can", "if", "be", "by", "with"}


def bag_of_words(text):
    raise NotImplementedError


def overlap(question, passage):
    raise NotImplementedError


def pick(question, passages, budget):
    # The "cut" approach: the first passages that fit.
    kept, used = [], 0
    for p in passages:
        if used + p["tokens"] <= budget:
            kept.append(p["id"])
            used += p["tokens"]
    return kept


def build_prompt(question, passages, budget):
    raise NotImplementedError

SPECIAL = {"<|system|>": 256, "<|user|>": 257, "<|assistant|>": 258, "<|end|>": 259}
PAD = 260
ROLE = {"system": "<|system|>", "user": "<|user|>", "assistant": "<|assistant|>"}


def encode_text(text):
    """Given. One token per byte. Special token strings must be removed before."""
    return list(text.encode("utf-8"))


def check(messages):
    roles = [m["role"] for m in messages]
    if any(r not in ROLE for r in roles):
        raise ValueError(f"unknown role in {roles}")
    rest = roles[1:] if roles and roles[0] == "system" else roles
    if "system" in rest:
        raise ValueError("a system message may only come first")
    if not rest or any(r != ("user" if i % 2 == 0 else "assistant") for i, r in enumerate(rest)):
        raise ValueError(f"user and assistant must take turns, starting with user: {roles}")
    for m in messages:
        if any(s in m["content"] for s in SPECIAL):
            raise ValueError("a message contains a special token")


def render(messages, add_generation_prompt=False):
    check(messages)
    text = "".join(ROLE[m["role"]] + m["content"] + "<|end|>" for m in messages)
    return text + ("<|assistant|>" if add_generation_prompt else "")


def encode_chat(messages):
    check(messages)
    if messages[-1]["role"] != "assistant":
        raise ValueError("the last message must be from the assistant")
    ids, labels = [], []
    for m in messages:
        body = encode_text(m["content"]) + [SPECIAL["<|end|>"]]
        ids += [SPECIAL[ROLE[m["role"]]]] + body
        labels += [-1] + (body if m["role"] == "assistant" else [-1] * len(body))
    return ids, labels


def fit(messages, max_tokens):
    head = messages[:1] if messages[0]["role"] == "system" else []
    turns = messages[len(head):]
    while turns:
        chat = head + turns
        if len(encode_chat(chat)[0]) <= max_tokens:
            return chat
        turns = turns[2:]
    return None


def pack(examples, length):
    rows, ids, labels = [], [], []
    for a, b in examples:
        if len(a) > length:
            raise ValueError(f"an example of {len(a)} tokens does not fit into {length}")
        if len(ids) + len(a) > length:
            rows.append((ids + [PAD] * (length - len(ids)), labels + [-1] * (length - len(ids))))
            ids, labels = [], []
        ids, labels = ids + list(a), labels + list(b)
    if ids:
        rows.append((ids + [PAD] * (length - len(ids)), labels + [-1] * (length - len(ids))))
    return rows


def trained_share(rows):
    labels = [x for _, row in rows for x in row]
    return sum(x != -1 for x in labels) / len(labels)

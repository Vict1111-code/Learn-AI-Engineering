ROLES = {"system", "user", "assistant"}


def estimate_tokens(text):
    return max(1, (len(text) + 3) // 4)


def message_cost(message):
    return 4 + estimate_tokens(message["content"])


def check_conversation(messages):
    if not messages:
        return [(0, "last not user")]
    problems = []
    previous = None
    first_chat = 1 if messages[0].get("role") == "system" else 0
    for i, m in enumerate(messages):
        role, content = m.get("role"), m.get("content")
        if role not in ROLES:
            problems.append((i, "bad role"))
        if not isinstance(content, str) or not content.strip():
            problems.append((i, "empty content"))
        if role == "system" and i != 0:
            problems.append((i, "system not first"))
        if role in ("user", "assistant"):
            if role == previous:
                problems.append((i, "same role twice"))
            previous = role
        if i == first_chat and role == "assistant":
            problems.append((i, "starts with assistant"))
    if messages[-1].get("role") != "user":
        problems.append((len(messages) - 1, "last not user"))
    return problems


def trim_history(messages, budget):
    head = [messages[0]] if messages and messages[0]["role"] == "system" else []
    rest = messages[len(head):]
    fixed = sum(message_cost(m) for m in head)
    if not rest or fixed + message_cost(rest[-1]) > budget:
        raise ValueError("the system message and the last message do not fit the budget")
    best = len(rest) - 1
    total = fixed
    for start in range(len(rest) - 1, -1, -1):
        total += message_cost(rest[start])
        if total > budget:
            break
        if rest[start]["role"] == "user":
            best = start
    return head + rest[best:]

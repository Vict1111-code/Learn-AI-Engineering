from collections import Counter


def _args(call, ignore):
    return {k: v for k, v in call.get("args", {}).items() if k not in ignore}


def same_call(e, a, ignore=()):
    return e["tool"] == a["tool"] and _args(e, ignore) == _args(a, ignore)


def exact_match(expected, actual, ignore=()):
    return len(expected) == len(actual) and all(same_call(e, a, ignore) for e, a in zip(expected, actual))


def in_order_match(expected, actual, ignore=()):
    i = 0
    for a in actual:
        if i < len(expected) and same_call(expected[i], a, ignore):
            i += 1
    return i == len(expected)


def any_order_match(expected, actual, ignore=()):
    used = [False] * len(actual)
    for e in expected:
        for j, a in enumerate(actual):
            if not used[j] and same_call(e, a, ignore):
                used[j] = True
                break
        else:
            return False
    return True


def tool_scores(expected, actual):
    matched = sum((Counter(c["tool"] for c in expected) & Counter(c["tool"] for c in actual)).values())
    precision = matched / len(actual) if actual else 0.0
    recall = matched / len(expected) if expected else 0.0
    return {"precision": round(precision, 3), "recall": round(recall, 3)}


def forbidden_calls(actual, forbidden):
    return [c for c in actual if c["tool"] in forbidden]

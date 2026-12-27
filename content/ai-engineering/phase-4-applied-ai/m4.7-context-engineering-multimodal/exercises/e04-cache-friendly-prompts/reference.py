def common_prefix(a, b):
    n = 0
    for x, y in zip(a, b):
        if x["text"] != y["text"]:
            break
        n += 1
    return n


def cache_report(prompts, min_tokens=512, read=0.1, write=1.25):
    calls, total_cost, uncached = [], 0.0, 0
    for i, p in enumerate(prompts):
        total = sum(b["tokens"] for b in p)
        uncached += total
        cached = 0
        if i > 0:
            shared = sum(b["tokens"] for b in p[:common_prefix(prompts[i - 1], p)])
            cached = shared if shared >= min_tokens else 0
        if total >= min_tokens:
            cost = cached * read + (total - cached) * write
        else:
            cached, cost = 0, float(total)
        calls.append({"total": total, "cached": cached, "cost": round(cost, 2)})
        total_cost += cost
    return {"calls": calls, "total_cost": round(total_cost, 2), "uncached_cost": uncached}


def first_breaks(prompts):
    out = []
    for prev, cur in zip(prompts, prompts[1:]):
        n = common_prefix(prev, cur)
        out.append(cur[n]["text"] if n < len(cur) and n < len(prev) else None)
    return out


def move_volatile_last(prompt, is_volatile):
    return [b for b in prompt if not is_volatile(b)] + [b for b in prompt if is_volatile(b)]

def _check(lengths, slots):
    if slots < 1 or any(n < 1 for n in lengths):
        raise ValueError("slots and every length must be at least 1")


def static_batching(lengths, slots):
    _check(lengths, slots)
    finish, start = [], 1
    for i in range(0, len(lengths), slots):
        batch = lengths[i:i + slots]
        finish += [start + n - 1 for n in batch]
        start += max(batch)
    return finish


def continuous_batching(lengths, slots):
    _check(lengths, slots)
    finish = [0] * len(lengths)
    free_at = [1] * slots          # the first step at which each slot is free
    for i, n in enumerate(lengths):
        s = min(range(slots), key=lambda j: (free_at[j], j))
        finish[i] = free_at[s] + n - 1
        free_at[s] = finish[i] + 1
    return finish


def summary(lengths, finish, slots):
    steps = max(finish)
    return {"steps": steps, "mean_finish": sum(finish) / len(finish),
            "throughput": sum(lengths) / steps, "busy": sum(lengths) / (slots * steps)}

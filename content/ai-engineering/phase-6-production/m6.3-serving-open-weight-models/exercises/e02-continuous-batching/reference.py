import heapq


def _summary(lengths, finish, batch_size):
    steps = max(finish) if finish else 0
    return {
        "finish": finish,
        "steps": steps,
        "mean_latency": round(sum(finish) / len(finish), 2) if finish else 0.0,
        "utilization": round(sum(lengths) / (batch_size * steps), 3) if steps else 0.0,
    }


def static_batching(lengths, batch_size):
    finish, start = [], 0
    for i in range(0, len(lengths), batch_size):
        group = lengths[i:i + batch_size]
        finish.extend(start + n for n in group)
        start += max(group)
    return _summary(lengths, finish, batch_size)


def continuous_batching(lengths, batch_size):
    finish = [0] * len(lengths)
    slots = []                       # (finish step, request index)
    waiting = list(range(len(lengths)))[::-1]
    for _ in range(min(batch_size, len(lengths))):
        i = waiting.pop()
        finish[i] = lengths[i]
        heapq.heappush(slots, (finish[i], i))
    while waiting:
        t, _ = heapq.heappop(slots)
        i = waiting.pop()
        finish[i] = t + lengths[i]
        heapq.heappush(slots, (finish[i], i))
    return _summary(lengths, finish, batch_size)

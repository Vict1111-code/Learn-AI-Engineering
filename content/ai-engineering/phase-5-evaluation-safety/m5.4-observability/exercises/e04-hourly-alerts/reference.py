def hourly(events):
    out = {}
    for e in events:
        cell = out.setdefault(e["key"], {}).setdefault(e["hour"], [0, 0])
        cell[0] += bool(e["bad"])
        cell[1] += 1
    return out


def baseline(counts, hours):
    bad = sum(counts[h][0] for h in hours if h in counts)
    total = sum(counts[h][1] for h in hours if h in counts)
    return bad / total if total else 0.0


def _over(cell, threshold, min_n):
    return cell[1] >= min_n and cell[0] / cell[1] > threshold


def alert_hours(counts, threshold, min_n):
    return sorted(h for h, c in counts.items() if _over(c, threshold, min_n))


def incidents(counts, threshold, min_n, run=2):
    starts, streak = [], []
    for h in sorted(counts):
        if _over(counts[h], threshold, min_n):
            streak.append(h)
            if len(streak) == run:
                starts.append(streak[0])
        else:
            streak = []
    return starts


def threshold_for(base, factor, floor):
    return max(base * factor, floor)

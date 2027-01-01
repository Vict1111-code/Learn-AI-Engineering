def bad_rate(events):
    if not events:
        return 0.0
    return round(sum(1 for e in events if e["bad"]) / len(events), 4)


def split_by(events, attr):
    out = {}
    for e in events:
        v = e["attrs"].get(attr)
        c = out.setdefault(v, [0, 0])
        c[0] += 1 if e["bad"] else 0
        c[1] += 1
    return {v: tuple(c) for v, c in out.items()}


def suspects(baseline, incident, attrs, min_count=20):
    rows = []
    for attr in attrs:
        base = split_by(baseline, attr)
        for value, (bad, total) in split_by(incident, attr).items():
            if total < min_count:
                continue
            b_bad, b_total = base.get(value, (0, 0))
            b_rate = b_bad / b_total if b_total else 0.0
            i_rate = bad / total
            rows.append((attr, value, round(b_rate, 4), round(i_rate, 4), round(i_rate - b_rate, 4)))
    rows.sort(key=lambda r: (-r[4], str(r[0]), str(r[1])))
    return rows


def first_bad_hour(events, attr, value, threshold, min_count=1):
    hours = {}
    for e in events:
        if e["attrs"].get(attr) == value:
            c = hours.setdefault(e["hour"], [0, 0])
            c[0] += 1 if e["bad"] else 0
            c[1] += 1
    for hour in sorted(hours):
        bad, total = hours[hour]
        if total >= min_count and bad / total >= threshold:
            return hour
    return None

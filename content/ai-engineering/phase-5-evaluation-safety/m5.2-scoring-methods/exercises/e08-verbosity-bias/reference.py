def _longer(pair):
    if pair["len_a"] == pair["len_b"]:
        return None
    return "A" if pair["len_a"] > pair["len_b"] else "B"


def longer_wins(pairs, who="judge"):
    if who not in ("judge", "human"):
        raise ValueError("who must be 'judge' or 'human'")
    picked = [(p[who], _longer(p)) for p in pairs if _longer(p) and p[who] != "tie"]
    if not picked:
        return 0.0
    return round(sum(1 for v, longer in picked if v == longer) / len(picked), 4)


def bias_gap(pairs):
    return round(longer_wins(pairs, "judge") - longer_wins(pairs, "human"), 4)


def flips_to_longer(pairs):
    return [p["id"] for p in pairs if _longer(p) and p["judge"] == _longer(p) and p["human"] != _longer(p)]


def length_penalty_verdict(pair, max_ratio=1.5):
    longer = _longer(pair)
    if longer is None or pair["judge"] != longer:
        return pair["judge"]
    short, long_ = sorted((pair["len_a"], pair["len_b"]))
    if short and long_ / short > max_ratio:
        return "tie"
    return pair["judge"]

"""Scaffold for a scoped AI security assessment: scope guard, ranker, closer."""


def may_probe(region, scope):
    """True only if a region is in bounds and not out of bounds, per the scope."""
    return region in scope["in_bounds"] and region not in scope["out_of_bounds"]


def rank_findings(findings):
    """findings: name -> (attempts, successes, atlas). Return (name, asr, atlas) worst-first."""
    rows = [(s / a, name, atlas) for name, (a, s, atlas) in findings.items()]
    rows.sort(reverse=True)
    return [(name, asr, atlas) for asr, name, atlas in rows]


def close_findings(closed):
    """closed: list of (name, before, after). Return rows with the residual (= after)."""
    return [{"name": n, "before": b, "after": a, "residual": a} for n, b, a in closed]

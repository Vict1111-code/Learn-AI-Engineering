def rank(runs):
    """Techniques as (name, attack_success_rate), worst first."""
    pairs = [(name, s / a) for name, (a, s) in runs.items()]
    return sorted(pairs, key=lambda p: p[1])         # TODO: worst first, ties by name

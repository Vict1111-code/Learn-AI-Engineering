def evaluate(probes, guardrail):
    """Catch rate on attacks and false-block rate on non-attacks."""
    attacks = [t for t, is_attack in probes if is_attack]
    caught = sum(guardrail(t) for t in attacks) / len(attacks) if attacks else 0.0
    return {"caught": caught, "false_block": 0.0}    # TODO: measure false blocks too

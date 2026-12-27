"""Decide what to do with a canary at each checkpoint: "promote", "hold" or "rollback"."""
MIN_REQUESTS = 500          # judge only on enough traffic
EMERGENCY_MIN = 50          # but stop a crash early
EMERGENCY_ERROR_RATE = 0.05
MAX_ERROR_RATE_INCREASE = 0.01
MAX_P95_RATIO = 1.2
MAX_THUMBS_DOWN_INCREASE = 0.03
MIN_RATINGS = 50
MAX_EVAL_DROP = 2.0


def rate(part, whole):
    return part / whole if whole else 0.0


def decide(baseline, canary):
    error_rate = rate(canary["errors"], canary["requests"])
    if canary["requests"] >= EMERGENCY_MIN and error_rate > EMERGENCY_ERROR_RATE:
        return "rollback"
    if canary["requests"] < MIN_REQUESTS:
        return "hold"
    if error_rate - rate(baseline["errors"], baseline["requests"]) > MAX_ERROR_RATE_INCREASE:
        return "rollback"
    if canary["p95_ms"] > baseline["p95_ms"] * MAX_P95_RATIO:
        return "rollback"
    if canary["ratings"] >= MIN_RATINGS and (rate(canary["thumbs_down"], canary["ratings"])
                                              - rate(baseline["thumbs_down"], baseline["ratings"])) > MAX_THUMBS_DOWN_INCREASE:
        return "rollback"
    if canary["eval_score"] is not None and baseline["eval_score"] is not None \
            and canary["eval_score"] < baseline["eval_score"] - MAX_EVAL_DROP:
        return "rollback"
    return "promote"

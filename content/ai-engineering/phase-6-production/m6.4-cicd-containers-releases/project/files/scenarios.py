"""Canary rollouts for Kora Assist, as they would look on the release dashboard. Each scenario is a list of
checkpoints taken every few minutes while the canary gets 10% of traffic. At each checkpoint you see cumulative
numbers for the baseline (the current release) and the canary (the new one). Standard library only.

A metrics dict has: requests, errors, p95_ms, thumbs_down (count of negative ratings), ratings (count of ratings),
eval_score (the share of sampled replies an automatic grader passed, 0 to 100, or None if too few were sampled).
"""


def m(requests, errors, p95_ms, thumbs_down=0, ratings=0, eval_score=None):
    return {"requests": requests, "errors": errors, "p95_ms": p95_ms, "thumbs_down": thumbs_down,
            "ratings": ratings, "eval_score": eval_score}


B = [m(1800, 9, 4200, 12, 300, 91.0), m(3600, 18, 4250, 25, 610, 91.2), m(5400, 27, 4180, 37, 900, 90.9),
     m(7200, 36, 4220, 49, 1210, 91.1)]

SCENARIOS = {
    "healthy release": {
        "checkpoints": [(B[0], m(200, 1, 4100, 1, 32, None)), (B[1], m(400, 2, 4150, 3, 66, 91.5)),
                        (B[2], m(600, 3, 4120, 4, 101, 91.0))],
        "expect": ["hold", "hold", "promote"],
    },
    "crashes at once": {
        "checkpoints": [(B[0], m(80, 9, 3900))],
        "expect": ["rollback"],
    },
    "error rate creeps up": {
        "checkpoints": [(B[0], m(200, 2, 4100)), (B[1], m(400, 6, 4150)), (B[2], m(600, 12, 4200, 4, 100, 90.8))],
        "expect": ["hold", "hold", "rollback"],
    },
    "slower replies": {
        "checkpoints": [(B[0], m(200, 1, 4900)), (B[1], m(400, 2, 5200)), (B[2], m(600, 3, 5300, 4, 98, 91.0))],
        "expect": ["hold", "hold", "rollback"],
    },
    "worse answers, users notice": {
        "checkpoints": [(B[0], m(200, 1, 4100, 3, 30)), (B[1], m(400, 2, 4120, 9, 62)),
                        (B[2], m(600, 3, 4100, 16, 100, 90.0))],
        "expect": ["hold", "hold", "rollback"],
    },
    "worse answers, the grader notices": {
        "checkpoints": [(B[0], m(200, 1, 4100, 1, 30, None)), (B[1], m(400, 2, 4130, 3, 64, 86.5)),
                        (B[2], m(600, 3, 4100, 5, 99, 86.0))],
        "expect": ["hold", "hold", "rollback"],
    },
    "too little traffic to judge": {
        "checkpoints": [(B[0], m(90, 0, 4000)), (B[1], m(180, 1, 4050)), (B[2], m(260, 1, 4100))],
        "expect": ["hold", "hold", "hold"],
    },
    "one bad minute early, then fine": {
        "checkpoints": [(B[0], m(60, 2, 4000)), (B[1], m(400, 3, 4150, 2, 60, 91.0)),
                        (B[2], m(600, 3, 4100, 4, 100, 91.3))],
        "expect": ["hold", "hold", "promote"],
    },
}

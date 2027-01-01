def agreement(records):
    raise NotImplementedError


def disagreements(records, top=3):
    raise NotImplementedError


def accuracy(records, which):
    raise NotImplementedError


def p95(values):
    raise NotImplementedError


def shadow_report(records, min_labelled=50, max_latency_ratio=1.2):
    return {"decision": "ready for canary"}

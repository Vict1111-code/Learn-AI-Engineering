class GateFailed(Exception):
    def __init__(self, index, output):
        super().__init__(f"gate {index} rejected the output")
        self.index, self.output = index, output


def chain(steps, gates, value):
    if len(steps) != len(gates):
        raise ValueError("steps and gates must have the same length")
    for i, (step, gate) in enumerate(zip(steps, gates)):
        value = step(value)
        if gate is not None and not gate(value):
            raise GateFailed(i, value)
    return value


def route(message, classify, handlers, default):
    label = classify(message)
    return label, handlers.get(label, default)(message)


def vote(checks, value, quorum):
    results = [bool(check(value)) for check in checks]
    return sum(results) >= quorum


def refine(draft, improve, judge, max_rounds):
    text, rounds = draft, 0
    ok, feedback = judge(text)
    while not ok and rounds < max_rounds:
        text = improve(text, feedback)
        rounds += 1
        ok, feedback = judge(text)
    return text, rounds, ok

HEADS = {"regression": "linear", "binary": "sigmoid", "multiclass": "softmax"}


def summary(n_inputs, layers):
    if n_inputs < 1:
        raise ValueError("a model needs at least one input")
    rows = []
    before = n_inputs
    for i, (units, activation) in enumerate(layers, start=1):
        if units < 1:
            raise ValueError(f"layer {i} has no units")
        rows.append({"name": f"dense_{i}", "units": units, "activation": activation,
                     "params": before * units + units})
        before = units
    return rows


def total_params(n_inputs, layers):
    return int(sum(row["params"] for row in summary(n_inputs, layers)))


def check_head(layers, task, n_classes=None):
    if task not in HEADS:
        raise ValueError(f"unknown task: {task}")
    if task == "multiclass":
        if n_classes is None or n_classes < 3:
            raise ValueError("multiclass needs n_classes of at least 3")
        want_units = n_classes
    else:
        want_units = 1
    units, activation = layers[-1]
    problems = []
    if units != want_units:
        problems.append(f"expected {want_units} units, found {units}")
    if activation != HEADS[task]:
        problems.append(f"expected {HEADS[task]}, found {activation}")
    return problems

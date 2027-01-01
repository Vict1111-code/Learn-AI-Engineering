def summary(n_inputs, layers):
    rows = []
    for i, (units, activation) in enumerate(layers, start=1):
        rows.append({"name": f"dense_{i}", "units": units, "activation": activation,
                     "params": n_inputs * units})            # forgets the bias and the previous layer
    return rows


def total_params(n_inputs, layers):
    raise NotImplementedError


def check_head(layers, task, n_classes=None):
    raise NotImplementedError

def plan_table(input_shape, plan):
    C, H, W = input_shape
    field, jump = 1, 1
    rows = []
    for layer in plan:
        kind = layer["type"]
        if kind == "conv":
            k, s, p = layer["k"], layer.get("s", 1), layer.get("p", 0)
            H2, W2 = (H + 2 * p - k) // s + 1, (W + 2 * p - k) // s + 1
            params = k * k * C * layer["out"] + layer["out"]
            C = layer["out"]
            if field is not None:
                field, jump = field + (k - 1) * jump, jump * s
        elif kind == "pool":
            k = layer["k"]
            H2, W2 = H // k, W // k
            params = 0
            if field is not None:
                field, jump = field + (k - 1) * jump, jump * k
        elif kind == "gap":
            H2 = W2 = 1
            params = 0
            field = None
        elif kind == "linear":
            params = C * H * W * layer["out"] + layer["out"]
            C, H2, W2 = layer["out"], 1, 1
            field = None
        else:
            raise ValueError(f"unknown layer type: {kind}")
        if H2 < 1 or W2 < 1:
            raise ValueError(f"the map became empty at a {kind} layer")
        H, W = H2, W2
        rows.append({"type": kind, "shape": (C, H, W), "params": params, "field": field})
    return rows


def totals(table):
    total = sum(row["params"] for row in table)
    largest = max((c * h * w for c, h, w in (row["shape"] for row in table)), default=0)
    return total, largest

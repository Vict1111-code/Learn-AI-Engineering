def plan_table(input_shape, plan):
    rows = []
    C, H, W = input_shape
    for layer in plan:
        if layer["type"] == "conv":
            H = W = H - layer["k"] + 1                # ignores stride and padding
            rows.append({"type": "conv", "shape": (layer["out"], H, W), "params": 0, "field": None})
            C = layer["out"]
    return rows


def totals(table):
    raise NotImplementedError

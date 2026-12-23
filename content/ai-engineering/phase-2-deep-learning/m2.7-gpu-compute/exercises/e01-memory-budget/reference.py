SIZES = {"float32": 4, "float16": 2, "bfloat16": 2, "int8": 1}
STATES = {"sgd": 0, "momentum": 1, "adam": 2}


def weight_bytes(params, dtype):
    if dtype not in SIZES:
        raise ValueError(f"unknown type {dtype!r}, choose one of {sorted(SIZES)}")
    return params * SIZES[dtype]


def training_budget(params, activations_per_example, batch, optimizer, mixed=False):
    if optimizer not in STATES:
        raise ValueError(f"unknown optimizer {optimizer!r}, choose one of {sorted(STATES)}")
    out = {
        "weights": params * (6 if mixed else 4),
        "gradients": params * 4,
        "optimizer": params * 4 * STATES[optimizer],
        "activations": activations_per_example * batch * (2 if mixed else 4),
    }
    out["total"] = sum(out.values())
    return out


def largest_batch(memory, params, activations_per_example, optimizer, mixed=False, reserve=0.1):
    fixed = training_budget(params, activations_per_example, 0, optimizer, mixed)["total"]
    room = (1 - reserve) * memory - fixed
    return max(0, int(room // (activations_per_example * (2 if mixed else 4))))


def inference_bytes(params, dtype):
    return round(weight_bytes(params, dtype) * 1.2)


def human(n):
    if n < 1000:
        return f"{n:.0f} B"
    for unit in ("KB", "MB", "GB", "TB"):
        n /= 1000
        if n < 999.95 or unit == "TB":
            return f"{n:.1f} {unit}"

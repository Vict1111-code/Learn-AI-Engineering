def quantize(values, bits):
    qmax = 2 ** (bits - 1) - 1
    top = max((abs(v) for v in values), default=0.0)
    scale = top / qmax if top else 1.0
    ints = [max(-qmax, min(qmax, round(v / scale))) for v in values]
    return ints, scale


def dequantize(ints, scale):
    return [q * scale for q in ints]


def quantize_groups(values, bits, group_size):
    out = []
    for i in range(0, len(values), group_size):
        ints, scale = quantize(values[i:i + group_size], bits)
        out.extend(dequantize(ints, scale))
    return out


def max_error(a, b):
    return round(max(abs(x - y) for x, y in zip(a, b)), 6)

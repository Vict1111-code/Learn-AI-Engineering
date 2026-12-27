TWO_WEEKS = 2016 * 600
LIMIT_BITS = 0x1D00FFFF


def target_from_bits(bits: int) -> int | None:
    size, mantissa = bits >> 24, bits & 0x007FFFFF
    if bits & 0x00800000 or mantissa == 0:
        return None
    return mantissa >> 8 * (3 - size) if size <= 3 else mantissa << 8 * (size - 3)


def bits_from_target(target: int) -> int:
    size = (target.bit_length() + 7) // 8
    mantissa = target << 8 * (3 - size) if size <= 3 else target >> 8 * (size - 3)
    if mantissa & 0x00800000:
        mantissa >>= 8
        size += 1
    return size << 24 | mantissa


def work(target: int) -> int:
    return 2**256 // (target + 1)


def retarget(bits: int, seconds: int) -> int:
    seconds = min(max(seconds, TWO_WEEKS // 4), TWO_WEEKS * 4)
    new = target_from_bits(bits) * seconds // TWO_WEEKS
    return bits_from_target(min(new, target_from_bits(LIMIT_BITS)))

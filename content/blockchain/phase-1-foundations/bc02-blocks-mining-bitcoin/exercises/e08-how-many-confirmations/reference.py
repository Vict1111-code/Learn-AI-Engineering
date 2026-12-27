import math


def attacker_success(q: float, z: int) -> float:
    if q >= 0.5:
        return 1.0
    p = 1 - q
    lam = z * q / p
    total, poisson = 1.0, math.exp(-lam)
    for k in range(z + 1):
        if k:
            poisson *= lam / k
        total -= poisson * (1 - (q / p) ** (z - k))
    return total


def blocks_needed(q: float, risk: float) -> int:
    if q >= 0.5:
        raise ValueError("with half of the work or more, no number of blocks is enough")
    z = 0
    while attacker_success(q, z) >= risk:
        z += 1
    return z


def desk_policy(amount: float, q: float, max_loss: float) -> int:
    z = 1
    while amount * attacker_success(q, z) > max_loss:
        z += 1
    return z

def next_base_fee(parent_base: int, gas_used: int, gas_target: int) -> int:
    if gas_used == gas_target:
        return parent_base
    if gas_used > gas_target:
        return parent_base + max(parent_base * (gas_used - gas_target) // gas_target // 8, 1)
    return parent_base - parent_base * (gas_target - gas_used) // gas_target // 8


def price(base: int, max_fee: int, max_priority: int) -> int:
    if max_priority > max_fee:
        raise ValueError("the tip cannot be more than the maximum fee")
    if max_fee < base:
        raise ValueError("the maximum fee is below the base fee: it cannot go into this block")
    return base + min(max_priority, max_fee - base)


def bill(base: int, max_fee: int, max_priority: int, gas_used: int) -> dict:
    p = price(base, max_fee, max_priority)
    return {"paid": p * gas_used, "burned": base * gas_used, "tip": (p - base) * gas_used}

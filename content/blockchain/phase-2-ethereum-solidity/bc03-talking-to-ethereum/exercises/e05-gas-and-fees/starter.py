def next_base_fee(parent_base: int, gas_used: int, gas_target: int) -> int:
    raise NotImplementedError


def price(base: int, max_fee: int, max_priority: int) -> int:
    raise NotImplementedError


def bill(base: int, max_fee: int, max_priority: int, gas_used: int) -> dict:
    raise NotImplementedError

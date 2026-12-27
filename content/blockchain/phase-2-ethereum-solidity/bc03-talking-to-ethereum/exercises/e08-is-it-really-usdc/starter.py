TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"


def official_usdc(chain_id: int) -> str:
    raise NotImplementedError


def sort_logs(logs: list[dict], chain_id: int, shop: str) -> dict:
    raise NotImplementedError

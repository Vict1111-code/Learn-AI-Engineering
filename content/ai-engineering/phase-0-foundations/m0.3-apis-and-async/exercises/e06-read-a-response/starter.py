def parse_response(raw: str) -> dict:
    raise NotImplementedError


def decide(response: dict, attempt: int, *, max_attempts: int = 3, base_delay: float = 0.5, max_wait: float = 60) -> tuple:
    raise NotImplementedError

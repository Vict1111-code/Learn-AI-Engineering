import json
import re


class RpcError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code, self.message = code, message


def quantity(n: int) -> str:
    raise NotImplementedError


def parse_quantity(text: str) -> int:
    raise NotImplementedError


def request(id: int, method: str, *params) -> str:
    raise NotImplementedError


def result(answer_text: str, id: int):
    raise NotImplementedError

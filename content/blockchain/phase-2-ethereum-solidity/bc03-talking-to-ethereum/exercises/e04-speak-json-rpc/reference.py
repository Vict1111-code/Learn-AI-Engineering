import json
import re


class RpcError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code, self.message = code, message


def quantity(n: int) -> str:
    if type(n) is not int or n < 0:
        raise ValueError(f"not a quantity: {n!r}")
    return hex(n)


def parse_quantity(text: str) -> int:
    if not isinstance(text, str) or not re.fullmatch(r"0x(0|[1-9a-f][0-9a-f]*)", text):
        raise ValueError(f"not a quantity: {text!r}")
    return int(text, 16)


def request(id: int, method: str, *params) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": id, "method": method, "params": list(params)})


def result(answer_text: str, id: int):
    try:
        answer = json.loads(answer_text)
    except ValueError:
        raise ValueError("the answer is not JSON")
    if not isinstance(answer, dict) or answer.get("id") != id:
        raise ValueError("this answer belongs to another request")
    if "error" in answer:
        raise RpcError(answer["error"].get("code"), answer["error"].get("message"))
    if "result" not in answer:
        raise ValueError("the answer has neither a result nor an error")
    return answer["result"]

import re
from typing import Literal, Optional

from pydantic import BaseModel, Field, ValidationError

SYSTEM = ("Turn the customer message into a support ticket. Reply with one JSON object with the fields "
          "category (billing, delivery, account or other), urgency (1 to 5), summary (at most 120 characters) "
          "and order_id (ORD- and six digits, or null).")


class Ticket(BaseModel):
    category: Literal["billing", "delivery", "account", "other"]
    urgency: int = Field(ge=1, le=5)
    summary: str = Field(min_length=1, max_length=120)
    order_id: Optional[str] = Field(default=None, pattern=r"^ORD-\d{6}$")


def extract_json(text):
    fenced = re.search(r"```(?:json)?\s*\n(.*?)```", text, re.S)
    if fenced:
        text = fenced.group(1)
    start, end = text.find("{"), text.rfind("}")
    if start == -1:
        raise ValueError("no JSON object found")
    return text[start:end + 1]


def parse_ticket(text):
    return Ticket.model_validate_json(extract_json(text))


def repair_message(error):
    if isinstance(error, ValidationError):
        lines = [f"- {'.'.join(str(p) for p in e['loc']) or 'reply'}: {e['msg']}" for e in error.errors()]
    else:
        lines = ["- no JSON object found"]
    return "\n".join(["Your last reply was not valid.", *lines, "Reply with only the corrected JSON object."])


def get_ticket(model, message, max_repairs=2):
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": message}]
    for calls in range(1, max_repairs + 2):
        reply = model(messages)
        try:
            return parse_ticket(reply), calls
        except (ValidationError, ValueError) as error:
            messages = messages + [{"role": "assistant", "content": reply}, {"role": "user", "content": repair_message(error)}]
    return None, max_repairs + 1


def run_batch(model, messages, max_repairs=2):
    report = {"first_try": 0, "after_repair": 0, "failed": 0, "calls": 0}
    for m in messages:
        ticket, calls = get_ticket(model, m, max_repairs)
        report["calls"] += calls
        report["failed" if ticket is None else "first_try" if calls == 1 else "after_repair"] += 1
    return report

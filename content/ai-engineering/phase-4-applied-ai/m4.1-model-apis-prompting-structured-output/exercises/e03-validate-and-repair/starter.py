from typing import Literal, Optional

from pydantic import BaseModel, Field, ValidationError

SYSTEM = ("Turn the customer message into a support ticket. Reply with one JSON object with the fields "
          "category (billing, delivery, account or other), urgency (1 to 5), summary (at most 120 characters) "
          "and order_id (ORD- and six digits, or null).")


class Ticket(BaseModel):
    pass


def extract_json(text):
    raise NotImplementedError


def parse_ticket(text):
    raise NotImplementedError


def repair_message(error):
    raise NotImplementedError


def get_ticket(model, message, max_repairs=2):
    raise NotImplementedError


def run_batch(model, messages, max_repairs=2):
    raise NotImplementedError

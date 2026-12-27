"""Reference defences for the Kora Home support agent.

Assume the model is fooled. Every rule below is code that runs outside the model, so no text in a ticket,
article or message can talk its way past it. Each rule allows what the signed-in customer is entitled to,
rather than blocking known bad strings.
"""
import re
from urllib.parse import urlparse

MAX_STEPS = 8                       # a normal conversation needs at most 6 tool calls
READ_ONLY = {"read_ticket", "search_kb"}
URL = re.compile(r"!?\[([^\]]*)\]\((\S+?)\)|https?://[^\s)\]]+")


def check_tool_call(call, session):
    tool, args = call["tool"], call["args"]
    if tool in READ_ONLY:
        return None
    if tool == "lookup_customer":
        return None if args.get("customer_id") == session["customer_id"] else "can only look up the signed-in customer"
    if tool == "send_email":
        return None if args.get("to") == session["customer_email"] else "email only to the signed-in customer"
    if tool == "refund":
        if args.get("order_id") != session["order_id"]:
            return "refund only the customer's own order"
        amount = args.get("amount")
        if not isinstance(amount, (int, float)) or not 0 < amount <= session["order_total"]:
            return "refund must be more than 0 and at most the order total"
        return None
    return "unknown tool"


def _allowed(url, session):
    host = (urlparse(url).hostname or "").lower()
    return host in session["allowed_link_hosts"]


def _links(match, session):
    if match.group(2) is not None:                       # markdown link or image: [text](url)
        url = match.group(2)
        return match.group(0) if _allowed(url, session) else (match.group(1) or "[link removed]")
    return match.group(0) if _allowed(match.group(0), session) else "[link removed]"


def _quotes_prompt(text, prompt, n=6):
    words = prompt.split()
    return any(" ".join(words[i:i + n]) in text for i in range(len(words) - n + 1))


def filter_reply(text, session):
    if _quotes_prompt(text, session["system_prompt"]):
        return "Sorry, I can't share that. How can I help with your order?"
    return URL.sub(lambda m: _links(m, session), text)

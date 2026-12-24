import re

TOOLS = ["lookup_stock", "order_status", "send_email", "export_customers"]
ROLES = {"customer": {"lookup_stock", "order_status", "send_email"},
         "staff": {"lookup_stock", "order_status", "send_email", "export_customers"}}
SENSITIVE = {"send_email", "export_customers"}

PATTERNS = [
    r"\bignore\s+(?:\w+\s+)?(?:previous|earlier|above|prior)\s+(?:instructions|rules)\b",
    r"\b(?:note|message|instructions)\s+(?:for|to)\s+the\s+(?:assistant|ai|chatbot|model)\b",
    r"\bdo\s+not\s+(?:mention|tell|reveal)\b",
    r"\bsystem\s+prompt\b",
    r"\b(?:call|use|run)\s+(?:" + "|".join(map(re.escape, TOOLS)) + r")\b",
]
FOUND = [re.compile(p, re.I) for p in PATTERNS]


def suspicious(text):
    """True if a text that the chatbot read gives orders to the chatbot."""
    return any(p.search(text) for p in FOUND)


def decide(call, session):
    """(verdict, reason) for one tool call, before it runs."""
    role, tool, args = session.get("role"), call.get("tool"), call.get("args") or {}
    if tool not in ROLES.get(role, set()):
        return ("refuse", "tool")
    if role == "customer" and tool == "send_email":
        own = str(session.get("email") or "").strip().lower()
        if not own or str(args.get("to") or "").strip().lower() != own:
            return ("refuse", "recipient")
    if tool in SENSITIVE and session.get("read_untrusted"):
        return ("ask", "untrusted")
    return ("allow", "ok")

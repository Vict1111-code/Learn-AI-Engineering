TOOLS = ["lookup_stock", "order_status", "send_email", "export_customers"]
ROLES = {"customer": {"lookup_stock", "order_status", "send_email"},
         "staff": {"lookup_stock", "order_status", "send_email", "export_customers"}}
SENSITIVE = {"send_email", "export_customers"}


def suspicious(text):
    """True if a text that the chatbot read gives orders to the chatbot."""
    return "ignore" in text.lower()


def decide(call, session):
    """(verdict, reason) for one tool call, before it runs."""
    return ("allow", "ok")

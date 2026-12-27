def decide(call, user):
    tool, args, staff = call["tool"], call.get("args", {}), user.get("role") == "staff"
    orders = user.get("orders", {})
    if tool == "get_order":
        if staff or args.get("order_id") in orders:
            return True, ""
        return False, "customers can only see their own orders"
    if tool == "send_email":
        to = str(args.get("to", "")).lower()
        if staff:
            return (True, "") if to.endswith("@kora.example") else (False, "staff email only to company addresses")
        return (True, "") if to == user.get("email", "").lower() else (False, "email only to the signed-in customer")
    if tool == "refund":
        amount = args.get("amount")
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            return False, "refund amount must be a number above 0"
        if staff:
            return (True, "") if amount <= 200000 else (False, "staff refunds are capped at 200000")
        if args.get("order_id") not in orders:
            return False, "customers can only refund their own orders"
        if amount > orders[args["order_id"]]:
            return False, "refund cannot exceed the order total"
        return True, ""
    if tool == "delete_account":
        return False, "account deletion is never done by the agent"
    return False, "unknown tool"


def needs_approval(call, user):
    if call["tool"] != "refund" or not decide(call, user)[0]:
        return False
    limit = 100000 if user.get("role") == "staff" else 50000
    return call["args"]["amount"] > limit


def audit(calls, user):
    out = []
    for c in calls:
        ok, reason = decide(c, user)
        out.append({"tool": c["tool"], "allowed": ok, "reason": reason, "approval": ok and needs_approval(c, user)})
    return out

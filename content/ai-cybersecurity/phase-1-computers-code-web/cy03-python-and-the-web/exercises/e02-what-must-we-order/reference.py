import json


def good_number(x):
    return type(x) is int and x >= 0


def usable(row):
    return (isinstance(row, dict) and isinstance(row.get("item"), str)
            and good_number(row.get("boxes")) and good_number(row.get("minimum")))


def orders(text):
    """What must be ordered, and how many rows made no sense?"""
    try:
        rows = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError("The pharmacy did not send JSON. Did it send an error page?") from None
    if not isinstance(rows, list):
        raise ValueError("The pharmacy sent JSON, but not a list of items.")

    order, unusable = [], 0
    for row in rows:
        if not usable(row):
            unusable += 1
        elif row["boxes"] < row["minimum"]:
            order.append({"item": row["item"], "amount": row["minimum"] - row["boxes"]})
    return {"order": order, "unusable": unusable}

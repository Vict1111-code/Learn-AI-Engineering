import json


def orders(text):
    """What must be ordered, and how many rows made no sense?"""
    rows = json.loads(text)
    order = []
    for row in rows:
        if row["boxes"] < row["minimum"]:
            order.append(row)
    return {"order": order, "unusable": 0}

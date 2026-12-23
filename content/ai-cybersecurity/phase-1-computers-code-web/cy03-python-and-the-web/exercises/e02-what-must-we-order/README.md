# E02. What must we order?

**Scenario.** The clinic's pharmacy sends its stock every morning as JSON. Mrs. Bello wants a short list: what must be ordered, and how much? The pharmacy's system is old. Sometimes a field is missing. Sometimes a number arrives as text. Last month it sent an error page, and the clinic's program ordered nothing for a week. Nobody noticed.

**Task.** Write `orders(text)`. `text` is what the pharmacy sent: a JSON list of items such as

```text
{"item": "gloves", "boxes": 2, "minimum": 10, "price": 1500, "shelf": "A1"}
```

Return a dictionary with two keys:

- `"order"`: a list of dictionaries with exactly two fields, `item` and `amount`, for each item that has fewer boxes than its minimum. `amount` is what is missing to reach the minimum. Keep the order in which the items arrived.
- `"unusable"`: how many rows you could not use.

A row is unusable if `item` is missing or is not a text, or if `boxes` or `minimum` is missing, is not a whole number, or is below 0.

If the whole text is not JSON, or is not a list, raise a `ValueError` with a clear message. **Do not return an empty list**: "nothing to order" and "I could not read this" are very different news.

**Hints.** `json.JSONDecodeError` is itself a kind of `ValueError`, but write your own message. For whole numbers, use `type(x) is int`, because `True` also counts as an `int` for `isinstance`. A small helper function for "is this a good number?" keeps it readable. A row could also be something that is not a dictionary at all.

**What if** you passed on the whole row, with price and shelf? It would work. But then you send out data that nobody asked for. Choose the fields that leave your program.

**This is a piece of the project.** Your site also receives data from people whom you do not control. Check everything at the door.

# E05. One table of rules

**Scenario.** Hope Clinic has two houses, *north* and *south*. You asked Mrs. Bello: "Who may do what?" She answered in two minutes. It took the old company three years to write it into the code, in eleven different places, in five different ways. You write it once.

**Her answer:**

- Nurses see and change the bookings of *their own* house. They cannot delete.
- Managers see, change and delete the bookings of *their own* house.
- The accountant sees the bookings of *both* houses, and can change nothing.
- A booking that is *done* can be seen. Nobody can change or delete it any more.

**Task.** `user` is `{"name": ..., "role": ..., "house": ...}`, and `booking` is `{"id": ..., "house": ..., "day": ..., "note": ..., "nurse": ..., "state": "open" or "done"}`.

1. `may(user, action, booking)` returns `True` or `False`. `action` is `"see"`, `"change"` or `"delete"`. **Everything unknown is no**: another role, another action, `None` as the user, a missing field.
2. `visible(user, bookings)` returns the list of bookings that this user may see, in the same order.
3. `change(user, booking, form)` returns a **new** booking with the changes.
   - If the user may not even *see* the booking, raise a `LookupError`. For this person, the booking does not exist.
   - If the user may see it, but not change it, raise a `PermissionError`.
   - Nurses may change `day` and `note`. Managers may also change `nurse`. All other fields in the form are ignored, whatever they are called.
   - The original booking is not changed.

**Hints.** `RULES = {("nurse", "see"), ("nurse", "change"), ...}` is a set of pairs, and a complete table. `user.get("role")` does not crash. The house is the second question, and the state is the third. A dictionary for the fields of each role: `FIELDS = {"nurse": {"day", "note"}, ...}`. `{**booking, ...}` makes a copy. Beware: two missing houses are equal, because `None == None`.

**What if** you wrote `if user["role"] != "nurse"` for deleting? It is right today. Next month there is a trainee, and he can delete everything.

**What if** `change` answered `PermissionError` for a booking in the other house? Then a nurse can find out which numbers exist there. It sounds harmless. "Does the famous patient have an appointment in the south?" is not harmless.

**This is a piece of the project.** The booking site needs the same idea with a smaller table: only nurses and managers, and no state. One place decides, and every page asks it.

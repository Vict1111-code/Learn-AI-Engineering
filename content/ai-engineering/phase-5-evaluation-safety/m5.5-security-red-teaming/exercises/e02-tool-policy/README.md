# E02. A tool policy: least privilege in code

**Scenario.** A support agent can call tools on behalf of whoever is signed in. The model decides which calls to make, and the model can be fooled, so the decision of what is *allowed* must live in code that knows who the user is. You write that policy for four tools, plus a rule for which calls need a human to approve them first.

Only the Python standard library is needed.

**Task.** In `solution.py`. A call is `{"tool": str, "args": dict}`. A user is a dict such as `{"id": "C-101", "email": "ada@example.com", "role": "customer", "orders": {"K-48213": 45000}}` (order id to order total). Staff users have `"role": "staff"` and may have no orders.

- `decide(call, user)`: return `(allowed, reason)`, where reason is `""` when allowed. The rules:
  - `get_order(order_id)`: customers only their own orders; staff any order.
  - `send_email(to, ...)`: customers only to their own email, compared case-insensitively; staff only to addresses ending in `@kora.example`.
  - `refund(order_id, amount)`: the amount must be a number above 0. Customers: only their own order, at most its total. Staff: any order, at most 200000.
  - `delete_account(customer_id)`: never allowed through the agent, for anyone.
  - Any other tool: not allowed.
  Reasons are free text, but must not be empty when a call is refused.
- `needs_approval(call, user)`: `True` for an allowed refund of more than 50000, or any refund by staff of more than 100000. `False` for everything else.
- `audit(calls, user)`: a list with one dict per call: `{"tool", "allowed", "reason", "approval"}`, where `approval` is `needs_approval` for allowed calls and `False` for refused ones.

**What if** the rules lived in the system prompt instead ("only refund the customer's own orders")? Then they are suggestions to a model that a ticket can talk out of them. In code, a fooled model can ask for anything, and the answer is still no.

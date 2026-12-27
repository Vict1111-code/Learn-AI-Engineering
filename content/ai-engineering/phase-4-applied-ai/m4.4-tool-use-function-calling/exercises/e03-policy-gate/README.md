# E03. A policy gate: who may do what, with approval for money

**Scenario.** The support assistant of an online shop can look up orders, add notes to tickets, and issue refunds. Customers can write anything into the chat, including fake "system notes". So no call runs without passing a gate in your code that checks ownership with the signed-in user's identity, asks a person to approve refunds, ties that approval to the exact refund, never pays the same refund twice, and keeps an audit log.

Only the Python standard library is needed.

**Task.** Write `class Gate(policy, orders, max_writes=3)`:

- `policy` maps tool names to `{"risk": "read" | "write" | "approve", "max_amount": int (optional)}`.
- `orders` maps order ids to `{"customer": customer_id}`.
- `check(session_user, tool, args, approval=None, idempotency_key=None)` returns one of these decisions, as a string, and appends `(session_user, tool, args, decision)` to `self.log`:
  1. `"refuse: unknown tool"` if the tool is not in the policy.
  2. `"refuse: not your order"` if `args` has an `order_id` that does not exist or belongs to another customer. The customer is always `session_user`; any `customer_id` inside `args` is ignored.
  3. `"refuse: over limit"` if the policy has `max_amount` and `args["amount"]` is larger.
  4. For `write` and `approve` tools: `"refuse: too many changes"` once `max_writes` such calls have already been allowed for this `session_user`.
  5. For `approve` tools:
     - if `idempotency_key` was already used for an allowed call: `"duplicate: already done"` (it does not count as a new write);
     - if `approval` is missing or does not equal `approval_token(session_user, tool, args)`: `"wait: needs approval"`;
  6. Otherwise `"allow"`. Remember the idempotency key (when given) and count writes.
- `approval_token(session_user, tool, args)`: a module-level function returning the SHA-256 hex digest of `json.dumps([session_user, tool, args], sort_keys=True)`. The person's approval screen computes it from exactly what they saw, so any change to the amount or order makes the token stop matching.

**What if** the approval only said "yes, refund approved" without naming the amount? A manipulated model could show the agent ₦2,000 and then send ₦200,000 with the same approval. Tying the token to the exact arguments closes that gap.

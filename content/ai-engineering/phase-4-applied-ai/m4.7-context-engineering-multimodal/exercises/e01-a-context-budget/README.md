# E01. A context budget: priorities, groups, shrinking and a cache-friendly order

**Scenario.** Your company's HR assistant sends each model call a system prompt, tool definitions, policy passages, notes about the employee, conversation history and the question. On long chats the provider rejects the call as too long, and nobody can tell which part grew. You write the context builder every call goes through: it reserves room for the answer, keeps what must be kept, fills the rest by priority, keeps related parts together, shrinks what may be shrunk, and puts stable parts first so the prefix can be cached.

Only the Python standard library is needed. Token counts are given, so no tokenizer is involved.

**Task.** In `solution.py`, write `class BudgetError(Exception)` and `build_context(parts, budget, reserve)`.

Each part is a dict: `name`, `tokens` (an int), `priority` (0 means it must be sent; larger numbers are less important), `stable` (bool), and optional `shrink_to` (an int: the part may be sent shortened to this many tokens) and `group` (a string: parts with the same group are kept or dropped together).

1. The space is `budget - reserve` (the reserve is room for the answer).
2. Every part with priority 0 must fit. If together they do not, raise `BudgetError` with a message naming them.
3. Then consider the rest in order of priority (smaller first); parts with equal priority keep their list order. A **group** is considered once, at the position of its first member, with its total tokens; it is added whole or dropped whole, and is never shrunk.
4. A part (not in a group) that fits whole is added. If it does not fit but has `shrink_to` and that fits, add it at `shrink_to` tokens and record it as shrunk. Otherwise drop it. Keep going after a drop: a later, smaller part may still fit.
5. Return a dict:
   - `order`: names of the kept parts, **stable parts first** in their original list order, then the others in their original list order;
   - `used`: tokens used (with shrunk parts counted at their `shrink_to`);
   - `dropped` and `shrunk`: names, in original list order.

**What if** the builder put the parts in priority order instead? Every change in what was dropped would change the order of what was sent, and the cached prefix would break on almost every call. Choosing **what** to send and choosing **where** it goes are separate steps.

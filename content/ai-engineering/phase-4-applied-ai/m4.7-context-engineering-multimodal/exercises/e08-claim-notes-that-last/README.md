# E08. Claim notes that last: newest value wins, pinned facts stay, the list stays short

**Scenario.** Lesson 3's structured notes, for the claims assistant. After each customer message, an extraction step (a model call) returns a few facts: `order_id`, `price`, `delivery_date`, `customer_asks`. The notes go into every call, so they must stay short and correct: a later message can correct an earlier fact ("sorry, the price was 18,500, not 15,800"), the facts an adjuster pinned must never be dropped, and when there are too many, the oldest unpinned facts go first. You write the update step and the renderer that puts the notes into the prompt.

Only the Python standard library is needed.

**Task.** Notes are a dict from a key to `{"value", "turn", "pinned"}`. A new fact is a dict `{"key", "value", "turn"}` with an optional `"pinned"` (default `False`).

- `update_notes(notes, facts, max_items)`: return `(new_notes, dropped)` without changing the input `notes`.
  1. Apply the facts in list order. A fact for a new key is added. A fact for an existing key replaces the value and the turn only if its `turn` is **at least** the stored turn (an older fact never overwrites a newer one). A key that was ever pinned stays pinned (`pinned` is the old flag *or* the new one), even when the value is not replaced.
  2. If the pinned keys alone are more than `max_items`, raise `ValueError`.
  3. While there are more than `max_items` notes, drop the unpinned note with the **smallest turn** (on a tie, the smallest key in alphabetical order). `dropped` is the list of dropped keys, in the order they were dropped.
- `render(notes)`: a string for the prompt. The first line is `Claim notes:`. Then one line per note, pinned notes first, each group sorted by key: `- KEY: VALUE (turn N)`, with ` [pinned]` at the end of pinned lines. With no notes, the string is `Claim notes: none`.

**Why this is a piece of the project.** Part B asks for claim notes "extracted once per claim and placed in every call", with pinned facts never summarised away. This is that store, with the two rules that matter: corrections win, and pinned facts survive.

**What if** the newest fact always won, even with an older turn? Extraction often runs again over old messages after a crash or a retry. Without the turn check, re-reading message 2 would overwrite the correction from message 9, and the assistant would quote the wrong price.

**What if** you dropped the oldest facts without looking at pins? The order number is usually the oldest fact in the thread, and the one every later answer needs. Pinning it is how the adjuster says "this one stays", and the code must obey.

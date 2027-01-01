# E05. Check the conversation, then make it fit

**Scenario.** A savings app in Abuja has a chat helper. Every turn, the app sends the model the whole conversation again, because the model remembers nothing (lesson 1). Two bugs reached production last month: a message with the role `"bot"` that one provider refused with a 400 error, and a long chat that grew past the model's context window. You write the two small functions that run before every call: one checks that the message list is well formed, the other cuts old turns so the request fits a token budget.

Only the Python standard library is needed.

**Task.** A message is a dict `{"role": ..., "content": ...}`.

- `estimate_tokens(text)` returns `max(1, (len(text) + 3) // 4)`: about four characters per token, which is a common rough rule for English. A real app uses the provider's tokenizer; the rule is enough to plan a budget.
- `message_cost(message)` returns `4 + estimate_tokens(message["content"])`. The 4 stands for the role and the separators that every message adds.
- `check_conversation(messages)` returns a list of problems, each a tuple `(index, code)`, in the order of the messages (an empty list means the conversation is fine). The codes:
  - `"bad role"`: the role is not `"system"`, `"user"` or `"assistant"`.
  - `"empty content"`: the content is not a string, or is only spaces.
  - `"system not first"`: a system message anywhere but at index 0.
  - `"same role twice"`: a user or assistant message with the same role as the message just before it (system messages do not count as "the message before").
  - `"starts with assistant"`: the first message after the system message (or the very first, if there is none) is an assistant message.
  - `"last not user"`: the list does not end with a user message. Use the index of the last message. An empty list gives `[(0, "last not user")]`.
  A message can have more than one problem; report them in the order of the list above.
- `trim_history(messages, budget)` returns a new list that fits the budget:
  - Keep the system message, if there is one at index 0.
  - From the other messages, keep the **longest tail** (the most recent messages) that starts with a user message and fits: the cost of the system message plus the cost of the tail is at most `budget`.
  - If even the system message plus the last message does not fit, raise `ValueError`.
  - Never change the input list.

**Why this is a piece of the project.** Your model client in the project builds one request from a provider-neutral conversation. These two checks go in front of every adapter, so a bad list fails in your code with a clear message instead of at the provider with a vague 400.

**What if** you cut the history in the middle of a turn, so that the kept part starts with an assistant message? Some providers refuse it, and the others get a reply to a question they cannot see. That is why the tail must start with a user message.

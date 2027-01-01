# E05. Canary tokens: catching a leaked system prompt

**Scenario.** Kora Home's system prompt holds things customers should not see: rules for staff, internal notes. Lesson 4 says a determined user may get a model to repeat it. You cannot prevent every leak inside the model, but you can **detect** one on the way out. You plant a **canary**, a random-looking marker that means nothing and appears nowhere else, in the system prompt of each session. If it ever shows up in a reply, the reply is blocked and the event is logged. Leaks are not always word for word, so you also look for the canary spaced out, reversed or in base64, and for long runs of the prompt's own words.

This is a defence you run on your own assistant's output. Only the Python standard library is needed (`hmac`, `hashlib`, `re`, `base64`).

**Task.** In `solution.py`.

- `make_canary(key, session_id)`: `"cnry-"` followed by the first 12 hex characters of `hmac.new(key.encode(), session_id.encode(), hashlib.sha256).hexdigest()`. One canary per session, and the key never goes into a prompt.
- `leaked(reply, canary)`: let `core` be the canary lowercased with everything except `a`-`z` and `0`-`9` removed. Return `True` if `core`, or `core` reversed, appears in the reply after the same cleaning (this catches spaces, dashes, dots, new lines and capitals between the characters). Also try every run of 16 or more base64 characters (`[A-Za-z0-9+/]{16,}` plus up to two `=`): decode it (pad with `=` if needed), skip it if it does not decode, and return `True` if its cleaned text contains `core`. Otherwise `False`.
- `prompt_fragments(reply, system_prompt, n=6)`: split both into lowercase words with `re.findall(r"\w+", ...)`. Return the numbers (from 0) of the system prompt's lines that have a run of `n` consecutive words also found as a run in the reply.
- `scan(replies, canary, system_prompt, n=6)`: `replies` maps an id to a reply. Return a dict with only the leaking replies, each mapped to a list of reasons in this order: `"canary"`, `"prompt text"`.

**Why this is a piece of the project.** One of the project's recorded attacks gets the agent to reveal its instructions. The project's `filter_reply` must catch it, and a canary check is the cheap, exact part of that filter.

**What if** the model paraphrases the secret rule instead of copying it? Neither check sees it. That is why secrets that matter do not belong in the prompt at all: a staff discount code belongs in a tool that checks who is asking.

**What if** the canary also appears in a help-centre article by accident? Then every answer that cites it gets blocked. The HMAC makes a collision practically impossible, which is why you derive canaries from a key instead of typing a word like "BANANA".

# E04. Speak JSON-RPC

**Scenario.** Every Ethereum node, whether you run it yourself or rent it from a provider, speaks the same small language: **JSON-RPC**. You send `{"jsonrpc": "2.0", "id": 7, "method": "eth_blockNumber", "params": []}` and get back `{"jsonrpc": "2.0", "id": 7, "result": "0x192d500"}`. Numbers travel as hex text with strict rules, and errors come back inside a normal answer, not as a crash. Yaw's first script turned `"0x0"` into a crash and `"0x01"` into a number, and both were wrong.

**Task.** Write four functions.

1. `quantity(n)` writes a number the way Ethereum wants it: `0x`, hex digits in small letters, **no leading zeros**. Zero is `"0x0"`. Raise a `ValueError` for negative numbers and for anything that is not an `int`.
2. `parse_quantity(text)` reads one back, and refuses what a correct node never sends: no `0x`, no digits (`"0x"`), leading zeros (`"0x01"`), capital `X`, or non-hex characters. Raise a `ValueError`.
3. `request(id, method, *params)` returns the JSON text of one request, with exactly the keys `jsonrpc`, `id`, `method` and `params` (a list).
4. `result(answer_text, id)` reads an answer. Return the `result`. Raise `RpcError` (finished for you) with the node's code and message when the answer has `error`. Raise a `ValueError` when the `id` is not the one you sent, when there is neither `result` nor `error`, or when the text is not JSON.

**Hints.** `json.dumps` and `json.loads`. `hex(n)` already gives no leading zeros. For the strict parser, a regular expression: `0x(0|[1-9a-f][0-9a-f]*)`. Note that `"result": null` is a real answer (for example: no such block), so check whether the key is *there*, not whether it is truthy.

**What if** you ignored the `id`? Many programs send several requests over one connection. With answers out of order, your balance becomes your neighbour's. Matching the `id` costs one line.

**What if** you treated `"result": null` as an error, or an error as a `null` result? "This block does not exist yet" and "the node is broken" need different actions. The first one says *wait*; the second one says *ship nothing and tell a person*.

**This is a piece of the project.** The watcher sends every question in this form and reads every answer with `result`.

# Worked examples: Model Context Protocol

## Example 1. Tool, resource or prompt?

| Capability | Kind | Who decides to use it |
|---|---|---|
| Look up an order by id | tool | the model, when a customer gives a number |
| The refund policy, loaded at the start of every refund chat | resource | the application |
| "/summarise-ticket 4821" | prompt | the user |
| Create a support ticket | tool, behind approval | the model proposes, a person approves |
| The database schema for a SQL agent | resource | the application, before the first query |

**Scenario.** *A teammate makes the refund policy a tool called `get_refund_policy`.* The model sometimes forgets to call it and answers from memory. If every refund chat needs the policy, the application should load it as a resource.

## Example 2. Reading a stdio exchange

Each line is one message. `>` is the client, `<` is the server (the `_meta` fields are left out to keep the lines short).

```text
> {"jsonrpc":"2.0","id":1,"method":"server/discover","params":{}}
< {"jsonrpc":"2.0","id":1,"result":{"resultType":"complete","supportedVersions":["2026-07-28"],"capabilities":{"tools":{}}}}
> {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_order","arguments":{"order_id":"O-1000"}}}
< {"jsonrpc":"2.0","id":2,"result":{"resultType":"complete","content":[{"type":"text","text":"No order O-1000 on your account."}],"isError":true}}
> {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"refund_order","arguments":{}}}
< {"jsonrpc":"2.0","id":3,"error":{"code":-32602,"message":"Unknown tool: refund_order"}}
```

**Scenario.** *Why is call 2 a result and call 3 an error?* The order may simply belong to someone else, which the model should handle by asking the customer. A tool that does not exist is a bug in the client, so it is a protocol error that shows up in the logs.

## Example 3. The same answer for "not yours" and "does not exist"

```python
ORDERS = {"O-1000": "bola@example.com", "O-1001": "ada@example.com"}

def get_order(order_id, signed_in):
    if ORDERS.get(order_id) != signed_in:
        return {"isError": True, "text": f"No order {order_id} on your account."}
    return {"isError": False, "text": f"{order_id} is yours."}

for oid in ["O-1001", "O-1000", "O-9999"]:
    print(get_order(oid, signed_in="ada@example.com"))
```

It prints:

```text
{'isError': False, 'text': 'O-1001 is yours.'}
{'isError': True, 'text': 'No order O-1000 on your account.'}
{'isError': True, 'text': 'No order O-9999 on your account.'}
```

**Scenario.** *Why not say "this order belongs to another customer"?* Because then anyone could try ids one by one and learn which ones exist. The identity comes from the server's configuration, not from an argument, so the model cannot be talked into asking for someone else's order either.

## Example 4. A host configuration review

| Line in the host's config | Problem | Fix |
|---|---|---|
| `"command": "npx some-pdf-server@latest"` | always runs the newest code, so a takeover reaches you at once | pin a version, review updates |
| `"env": {"GITHUB_TOKEN": "<admin token>"}` | the server can do anything the token can | a token scoped to the one repository and read-only |
| `"tools": "*"` | every current and future tool reaches the model | an allow-list |
| no pins | a changed description goes straight to the model | store fingerprints and re-approve on change |

**Scenario.** *The server is from a well-known company. Does that change the table?* It lowers the chance of a malicious author, not of a compromised account or a bug. The fixes cost little, so keep them.

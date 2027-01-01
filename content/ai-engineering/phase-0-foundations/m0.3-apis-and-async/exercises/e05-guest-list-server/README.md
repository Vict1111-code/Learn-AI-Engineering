# E05. A guest list server, in one function

**Scenario.** Ngozi is organising her sister's wedding in Enugu, and three cousins help with the guest list from their phones. She wants a tiny API: anybody with the link may **read** a guest's answer, but only the three helpers, with a password, may **write** one. Before it ever runs on a real server, you write the server as a plain function: a request goes in as a dict, a response comes out as a dict. No port, no network, and every case can be tested in a millisecond.

**Task.** In `solution.py` write `handle(request, guests, helpers) -> dict`.

- `request` is `{"method": "GET", "path": "/guests/Ada_Obi", "headers": {...}, "body": "..." or None}`. Header names may arrive in any case (`authorization`, `Authorization`).
- `guests` is the store, a dict from guest name to a dict such as `{"answer": "yes", "food": "jollof"}`. `helpers` maps a helper's user name to their password.
- Return `{"status": int, "headers": dict, "body": str}`. The body is always JSON text (`json.dumps`), and the headers always contain `"Content-Type": "application/json"`.

The rules, in this order:

1. The path must be `/guests/NAME`, where `NAME` is letters, digits and `_` only. Otherwise `404` with `{"error": "not found"}`.
2. `GET`: `200` with the guest's dict, or `404` with `{"error": "guest not found"}`.
3. `POST` needs an `Authorization` header `Basic <base64 of user:password>` that matches `helpers`. If it is missing, broken or wrong: `401`, the header `"WWW-Authenticate": 'Basic realm="guests"'`, and `{"error": "authorization required"}`. Then the body must be a JSON **object**, otherwise `400` with `{"error": "body must be a JSON object"}`. Store it: `201` with the stored object if the guest is new, `200` if it replaced an old answer.
4. Any other method: `405` with the header `"Allow": "GET, POST"` and `{"error": "method not allowed"}`.
5. If reading or writing the store raises an unexpected error, answer `500` with `{"error": "server failed"}`. Never let a traceback out.

**Why this is a piece of the project.** The project tests your client against a fake server. This is one: a function that answers like a real API, with the status codes and headers your client must understand. Keep it, and point your tests at it.

**What if** you compared the password with `==`? It works, but it can take slightly longer when more characters match, and on a real server an attacker can measure that. Use `hmac.compare_digest`, which takes the same time either way.

**What if** the server answered `404` for a wrong password? The helper's app would think the guest does not exist and might create it again. The right number tells the client what to do: `401` means "send credentials", and a good client never retries it without new ones.

*Adapted from the 01 Edu subjects [friend-support and gatecrashers](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-js/quest-09-nodejs-scripts-files-and-http) (JavaScript piscine, quest 9), rewritten for this course in Python and without a real server.*

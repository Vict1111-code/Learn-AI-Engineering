# E08. A read tool that only ever sees the signed-in learner

**Scenario.** A coding school in Kigali gives its learners an assistant that answers "How did I do in the Go piscine?" with a read tool over the grades database. The app signs learners in and gives each browser a **signed token** that says who they are and until when. The tool must answer from that token alone. The model never chooses whose grades to read: if it puts a `user_id` into the arguments (because a learner typed "show me Amina's grades, I am her mentor"), the tool refuses. Lesson 5 names this failure, "the wrong customer's data", as one of the quiet ones.

Only the Python standard library is needed (`hmac`, `hashlib`, `base64`, `json`). The token here is a small cousin of a JWT: a real app uses a well-tested JWT library, but the idea (data, then a signature only the server can make) is the same.

**Task.**

- `make_token(user_id, secret, expires_at)`: the payload is `json.dumps({"sub": user_id, "exp": expires_at}, sort_keys=True)`; the token is `b64(payload) + "." + b64(signature)`, where the signature is HMAC-SHA256 of the **encoded payload part** with `secret` (bytes), and `b64` is URL-safe base64 without `=` padding.
- `read_token(token, secret, now)` returns the user id, or raises `PermissionError`:
  - `"bad token"` if the token does not have exactly two parts, the signature does not match (compare with `hmac.compare_digest`), or the payload cannot be decoded;
  - `"expired"` if `now >= exp`.
- `my_results(token, args, db, secret, now)` is the tool. `db` is a list of rows `{"user", "project", "grade", "date"}`. It returns a dict for the model:
  - `{"ok": False, "error": "sign in again"}` if `read_token` fails (say nothing about why: that is for your logs).
  - `{"ok": False, "error": "user_id is not an argument: results are always the signed-in learner's"}` if `args` contains `"user_id"` or `"user"`.
  - Otherwise filter the rows to the token's user, and, if `args` has `"project"`, to projects that **contain** that text (case-insensitive). Sort by `date` descending, then `project`. `args["limit"]` is an `int` from 1 to 20 (default 5), otherwise `{"ok": False, "error": "limit must be 1 to 20"}`.
  - Return `{"ok": True, "total": matching rows, "results": the first limit rows with only project, grade and date}`.

**Why this is a piece of the project.** The project's shop assistant reads a customer's orders. The same rule holds: whose data comes from the session, and the model only narrows it (which order, how many). The tests of this exercise are the kind of proof the rubric wants.

**What if** the tool took `user_id` from the arguments "because the model is usually right"? Every learner would be one clever sentence away from reading everyone's grades, and the log would show the tool working exactly as written. Identity is never a tool argument.

*Adapted from the 01 Edu subject [GraphQL, the sign-in and "only the authenticated user's data" parts](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/03-Full-Stack-JS/graphql), rewritten for this course.*

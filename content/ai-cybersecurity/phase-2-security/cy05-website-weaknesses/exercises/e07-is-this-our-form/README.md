# E07. Is this our form?

**Scenario.** The manager is signed in to the booking site. In another tab, she reads a recipe. On Monday, three bookings are gone. The log says that *she* deleted them, on Saturday, at 21:14. She was cooking.

**Task.** Write two functions.

1. `protect(app)` adds the protection to an existing Flask app:
   - In every template, `{{ csrf_token() }}` gives the secret value of this session. It is made with `secrets`, has at least 32 characters, and stays the same during the session. Different visitors have different values.
   - Every request with a method other than `GET`, `HEAD` and `OPTIONS` needs this value, in the form field `csrf` or in the header `X-CSRF-Token`. Otherwise, the answer is **400**, and the function behind the address is *not* called.
   - If a session has no value yet, nothing fits. Two empty values are not equal here.
   - Compare with `hmac.compare_digest`. Strange letters must not cause a crash.
2. `safe_next(target)` says where to go after the login. It returns `target` if it is a path on our own site, and otherwise `"/"`.
   - Good: `/`, `/bookings?day=2`, `/a//b`
   - Everything else: another address, `//example.org`, a path without `/` at the beginning, a text with `\`, with a line break or with another sign that cannot be printed, an empty text, `None`.

**Hints.** `app.jinja_env.globals["csrf_token"] = csrf_token` makes a function available in all templates. `session.setdefault(...)` returns the old value or stores the new one. `request.form.get("csrf") or request.headers.get("X-CSRF-Token") or ""`. `compare_digest` wants `bytes`, so `.encode()`. `@app.before_request` runs before every function, and `abort(400)` stops there. For the path: `target.startswith("/")`, `target.startswith("//")`, `target.isprintable()`.

**What if** you put the secret value into a cookie and compared the cookie with the form? There are safe ways to do this, and many unsafe ones. The session is simple, and it is signed.

**What if** you protected only "important" forms? Then every new form needs a decision, and one day somebody decides wrongly. Protect all of them, and let nobody think about it.

**This is a piece of the project.** Two lines in the booking site: `protect(app)`, and one hidden field in every form.

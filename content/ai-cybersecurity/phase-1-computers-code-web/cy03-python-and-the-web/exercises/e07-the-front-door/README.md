# E07. The front door

**Scenario.** You have forms, a database and accounts. Now you join them: people sign in, the site remembers them, and they can leave.

**Task.** Write `create_app(password_ok)`. It returns a Flask app. `password_ok(name, password)` is given to you: it says `True` or `False`. The routes:

| Request | Answer |
| --- | --- |
| `GET /login` | a form with `name` and `password`, method POST. The password field has `type="password"` |
| `POST /login`, correct | remembers the user, and redirects to `/` |
| `POST /login`, wrong | status **401**, the form again, with the text `Wrong name or password.` The same text in every case, and without the password that was typed |
| `GET /` , signed in | a page that contains `Signed in as ` and the name, and a logout **form** (POST to `/logout`) |
| `GET /`, not signed in | redirects to `/login` |
| `POST /logout` | forgets the user, and redirects to `/login` |

Also:

- `app.secret_key` comes from the environment variable `NOTES_SECRET`. If it is not set, use a new random one: `secrets.token_hex(32)`. Never write a fixed key into the code.
- The session cookie is `HttpOnly` and `SameSite=Lax`.
- Clear the session *before* you put the user in.

**Hints.** `app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")`. `os.environ.get("NOTES_SECRET") or secrets.token_hex(32)`. After a logout with `GET`, the answer should be 405, which happens by itself if you use `@app.post`.

**What if** the logout were a simple link? Any page on the internet could contain an invisible picture with the address `/logout`, and your users would be thrown out again and again. It is only annoying here. For `/delete-account`, it is not.

**What if** you wrote `secret_key = "secret"`? There are lists of common keys, and programs that try them against a cookie in seconds. With the key, the attacker signs his own cookie: `{"user": "bello"}`. No password is needed.

**This is a piece of the project.** It is the door of your notes site.

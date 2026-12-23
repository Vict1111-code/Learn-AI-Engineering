# E01. No door without a rule

**Scenario.** Hope Clinic has bought a booking site from a small company. The company does not exist any more, and nobody knows the code. Before you read it, you want a map: which doors are there, and who can really open them? A human who checks 30 doors with 3 roles makes 90 attempts, and falls asleep at 40. You write the test that does not fall asleep.

**Task.** Write `check_doors(app, table, client_for, values)`. It returns a **sorted** list of sentences, and an empty list if everything is as it should be.

- `app` is a Flask app. Take all doors from `app.url_map.iter_rules()`, except the endpoint `static`. For each rule, look at the methods, but not at `HEAD` and `OPTIONS`.
- A door is written as `"GET /bookings/<int:number>"`: method, space, `rule.rule`.
- `table` says for each door which roles may open it: `{"GET /bookings/<int:number>": {"nurse", "manager"}, ...}`. The roles are `"nobody"`, `"nurse"` and `"manager"`.
- `client_for(role)` gives you a **new** test client that is signed in with this role.
- `values` has a value for each part of an address: `{"number": 1}`.

The sentences:

| Sentence | When |
| --- | --- |
| `"GET /export: not in the table"` | the door exists, but nobody has decided who may use it. Do not try it out |
| `"GET /export: open for nurse"` | this role gets in, and should not |
| `"GET /export: closed for manager"` | this role does not get in, and should |
| `"GET /old: does not exist"` | the table has a door that the app does not have |

Somebody "gets in" if the status is below 400, **except** for a redirect to `/login`.

**Hints.** Build the address inside `with app.test_request_context():` with `url_for(rule.endpoint, **{name: values[name] for name in rule.arguments})`. Use `client.open(address, method=method)`. For the redirect: `answer.status_code in (301, 302, 303)` and `answer.headers["Location"].startswith("/login")`. A new client for every attempt is important: a `POST /logout` would otherwise change the next one.

**What if** you took the doors from the table, and not from the app? Then the forgotten door `/export` would stay forgotten. The program knows its doors better than any list.

**What if** you ran this against the real site? It opens *every* door, also "delete everything". Such a test belongs to a copy with made-up data, and never to a system that people use.

**This is a piece of the project.** It is the first test in your `test_security.py`.

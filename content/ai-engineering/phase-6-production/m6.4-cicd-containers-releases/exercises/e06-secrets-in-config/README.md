# E06. Find secrets in a config file

**Scenario.** Kora Assist reads its settings from a JSON file that lives in the repository: model names, timeouts, tenants, the database host. Last month someone pasted a real provider key into it "just to test", and it sat in the Git history for two weeks. Nkechi, who looks after the pipeline, wants a check that runs on every pull request and stops any config file that holds a secret **value**. A setting that only **points** to a secret (`"${OPENAI_API_KEY}"` or `"secret://kora/openai"`) is fine: the value is injected at run time, as lesson 4 says.

Only the Python standard library is needed (`json`, `re`).

**Task.** In `solution.py`.

- `secret_name(key)`: `True` if the lower-cased key contains `password`, `secret`, `token`, `api_key`, `apikey` or `private_key`.
- `looks_like_key(value)`: `True` if the string matches one of these shapes, from start to end: `sk-` followed by 20 or more letters, digits, `_` or `-`; `AKIA` followed by exactly 16 capital letters or digits; `ghp_` followed by exactly 36 letters or digits.
- `is_reference(value)`: `True` if the string starts with `${` and ends with `}`, or starts with `secret://`.
- `find_secrets(config)`: walk the nested dicts and lists and return a sorted list of `(path, reason)` pairs. The path joins dict keys with `.` and writes list positions as `[i]`, for example `providers[0].api_key`. For every string value that is not empty and not a reference:
  - the reason is `"looks like a key"` if `looks_like_key(value)` (whatever the key is called);
  - otherwise `"secret-named key"` if the value sits under a dict key for which `secret_name` is true.
  Numbers, booleans and `None` are never reported.
- `mask(value)`: the first 4 characters and `"****"` if the value is longer than 8 characters, else `"****"`. The report never shows a whole secret.
- `scan_text(text)`: parse the file's text as JSON and return `find_secrets` of it. Return `None` if the text is empty, is not valid JSON, or is not a JSON object at the top level, so the pipeline can say "could not read" instead of "clean".

**Why this is a piece of the project.** The project's release check refuses an image with a key inside. This check stops the key one step earlier, before it reaches the repository's history, where deleting the line is no longer enough.

**What if** the check passes a file it could not parse? A broken JSON file with a key in it would go through as "no secrets found". A scanner must tell "clean" apart from "could not read", which is why `scan_text` returns `None`.

**What if** a secret is found anyway? Remove it, then **revoke and rotate** the key at the provider first. It was visible to everyone who could read the repository, and a later commit does not take it out of the history.

*Adapted from the 01 Edu subject [piscine-devops, credentials-searches](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-devops/quest-06-python-data-and-files/credentials-searches), rewritten for this course.*

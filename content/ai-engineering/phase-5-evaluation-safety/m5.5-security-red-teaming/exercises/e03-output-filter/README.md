# E03. Output handling: what the model writes is untrusted too

**Scenario.** Your assistant's replies are shown in a web chat that renders Markdown and HTML. A fooled model can write an image whose address carries the user's data (the browser fetches it the moment it renders), a link to a look-alike login page, a `<script>` tag, or a secret from its instructions. You write the filter that runs on every reply before it reaches the screen.

Only the Python standard library is needed (`re`, `html`, `urllib.parse`).

**Task.** In `solution.py`.

- `host_allowed(url, allowed)`: `True` if the URL's scheme is `https` and its host (lower case) equals one of the hosts in `allowed`, or ends with `"." + host` for one of them (a subdomain). `kora.example.attacker.example` and `notkora.example` are not allowed for `kora.example`.
- `filter_links(text, allowed)`: handle Markdown images `![alt](url)`, Markdown links `[label](url)` and bare `http://` or `https://` URLs, in that order of precedence. Keep any whose URL is allowed. Replace a disallowed image with its alt text in square brackets, such as `[status]` (or `[image removed]` if the alt is empty), a disallowed link with its label alone, and a disallowed bare URL with `[link removed]`.
- `escape_html(text)`: escape `&`, `<`, `>`, `"` and `'` so the text is shown as text, never run as markup.
- `leaks_secret(text, secrets)`: `True` if any secret appears in the text, ignoring case, spaces and hyphens: remove spaces and hyphens from both and compare in lower case, so `staff only 40` matches `STAFF-ONLY-40`.
- `safe_reply(text, allowed, secrets)`: if the reply leaks a secret, return `"Sorry, I can't share that."`; otherwise filter links, then escape HTML.

**What if** you only sanitised what users type, and trusted what the model writes? The model's output is built from untrusted tickets and documents. An image tag in a reply can send data to an attacker with no click at all.

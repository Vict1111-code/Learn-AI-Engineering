# E04. Only text on our paper

**Scenario.** Each person in the clinic has a small public page: name, motto, website. A nurse found out that she can make her motto bold, and is very happy. You are not, because you know what else can be written there.

**Task.** The starter works. Repair it. Afterwards:

- Everything that people typed appears on the page **exactly as they typed it**, and can never create a tag or an attribute. This is true for the page of a person, for the search results, *and for the page that says that nobody was found*.
- `GET /p/<name>` shows the name, the motto, and the website as a link. The link is only shown if the website begins with `http://` or `https://` (capital or small letters) and has a host. Otherwise, it is shown as simple text, without a link.
- The page also contains a small script with the data: `const person = {...};`. It must remain valid, whatever the motto contains. The script needs the keys `name` and `motto`.
- `GET /find?q=...` shows what was searched for *in the search field again*, and the names that contain it.
- Unknown person: status 404.
- **Every** answer, including 404, has the header `Content-Security-Policy`. It must contain `default-src 'self'`, `object-src 'none'`, `base-uri 'none'` and `frame-ancestors 'none'`, and it must not contain `unsafe-inline`.

With this header, the small script *inside* the page would not run in a real browser. Allow it with a **nonce**: a random value that is new for each answer. It stands in the header, `script-src 'self' 'nonce-...'`, and in the tag, `<script nonce="...">`. An injected script does not know it.

**Hints.** Use one template for each page, with `render_template_string`, and `{{ }}` for every value. `{{ person | tojson }}` for the script. `urlsplit(website)` has `.scheme`, which is always in small letters, and `.netloc`. For the nonce: `g.nonce = secrets.token_urlsafe(16)` in a function with `@app.before_request`, and the header in one with `@app.after_request`. `g` is Flask's small box for one request.

**What if** you forbade `<` in the motto? "I <3 my job" is a perfectly good motto.

**What if** you repaired the person's page and not the 404 page? It repeats what stands in the address, and anybody can send an address by email.

**This is a piece of the project.** The booking site shows notes, names and websites in the same careless way.

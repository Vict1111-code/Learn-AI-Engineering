# E02. The first reader

**Scenario.** The code of the booking site is long, and nobody has cleaned it up for years. You want to spend your clear morning hours on the difficult questions, and not on searching for `debug=True`. So you write a small helper that reads first, and marks the lines where a human should look.

**Task.** Write `look(source)`. `source` is Python code as text. Return a **sorted** list of tuples `(line, reason)`:

| Reason | Where |
| --- | --- |
| `"glued SQL"` | a call of `.execute`, `.executemany` or `.executescript` whose first argument is glued: an f-string **with a value in it**, a `+` or `%`, or a call of `.format` |
| `"shell"` | a call of `os.system`, or any call with `shell=True` |
| `"unescaped HTML"` | a call of `Markup` whose first argument is not a fixed text |
| `"template from data"` | a call of `render_template_string` whose first argument is not a fixed text |
| `"debug mode"` | any call with `debug=True` |
| `"secret in the code"` | an assignment of a fixed text to something whose name ends with `secret_key`, with capital or small letters, such as `app.secret_key` or `SECRET_KEY` |

The line is the line of the *call* or of the *assignment*. Each pair appears only once.

- **Never run the code.** Only read it, with `ast.parse`.
- If it is not valid Python, raise a `ValueError` in your own words.

**Hints.** `for node in ast.walk(tree)`. A call is `ast.Call`. For `db.execute(...)`, `node.func` is an `ast.Attribute` with `.attr == "execute"`. For `Markup(...)`, it is an `ast.Name` with `.id`. A small helper that returns the last part of the name in both cases saves work. An f-string is `ast.JoinedStr`, and the values in it are `ast.FormattedValue`. A fixed text is an `ast.Constant` with a `str`. Keywords: `node.keywords`, each with `.arg` and `.value`. Assignments are `ast.Assign`, with `.targets`. `SyntaxError` is the error for broken code.

**What if** you searched with `if "execute(f" in line`? Then you find it in comments, and you miss it when the f-string begins on the next line. Read the structure and not the letters.

**What does your tool miss?** `question = f"..."` in one line, and `db.execute(question)` in the next. Try it. A tool that finds nothing has not proved anything.

**This is a piece of the project.** Run it over the booking site first. Then the real review begins.

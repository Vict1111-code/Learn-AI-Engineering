# E04. A form that cannot bite

**Scenario.** The clinic wants a page where a patient can leave a message for the nurse. The page shows the messages. Somebody will certainly type something strange, by accident or on purpose.

**Task.** Write `create_app()`. It returns a Flask app with two routes:

- `GET /` shows a form (`method="post"`) with two fields, `name` and `message`, and below it all the messages so far, the newest first.
- `POST /` receives a message.
  - Remove spaces at the beginning and the end of both fields.
  - `name` must have 1 to 40 characters, and `message` 1 to 500. If not, answer with status **400** and show the form again, with a short explanation and **with what was typed still in the fields**. Nobody likes to write a message twice.
  - If everything is fine, save it in a list and **redirect** to `/`.

Whatever people type must appear on the page exactly as they typed it, and must never *do* anything.

**Hints.** Put the list inside `create_app`, so that each app starts empty. Use one template for everything, with `render_template_string`. To keep the text in the field: `<input name="name" value="{{ name }}">`, with the quotes. A `<textarea>` has its text between the tags. For the newest first: `{% for m in messages | reverse %}`.

**What if** you leave out the quotes in `value={{ name }}`? The name `x onmouseover=alert(1)` contains no `<` at all. Escaping does not change it, and it becomes an attribute of your field. The tests try it.

**This is a piece of the project.** The form for a new note is exactly this, plus a database.

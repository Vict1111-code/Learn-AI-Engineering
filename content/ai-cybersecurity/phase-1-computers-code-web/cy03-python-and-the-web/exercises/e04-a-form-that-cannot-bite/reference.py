from flask import Flask, redirect, render_template_string, request

PAGE = """
<h1>Messages for the nurse</h1>
{% if problem %}<p role="alert">{{ problem }}</p>{% endif %}
<form method="post">
  <label>Your name <input name="name" value="{{ name }}" maxlength="40" required></label>
  <label>Message <textarea name="message" maxlength="500" required>{{ message }}</textarea></label>
  <button>Send</button>
</form>
{% for m in messages | reverse %}<p><b>{{ m.name }}</b>: {{ m.message }}</p>
{% endfor %}
"""


def create_app():
    app = Flask(__name__)
    messages = []

    def page(problem="", name="", message=""):
        return render_template_string(PAGE, problem=problem, name=name, message=message, messages=messages)

    @app.get("/")
    def home():
        return page()

    @app.post("/")
    def send():
        name = request.form.get("name", "").strip()
        message = request.form.get("message", "").strip()
        if not 1 <= len(name) <= 40:
            return page("Please give a name of up to 40 characters.", name, message), 400
        if not 1 <= len(message) <= 500:
            return page("Please write a message of up to 500 characters.", name, message), 400
        messages.append({"name": name, "message": message})
        return redirect("/")

    return app

from flask import Flask, abort, redirect, render_template_string, request, session

HOME = """<h1>My notes</h1>
{% for number, note in notes.items() %}<p><a href="/notes/{{ number }}">{{ note.text }}</a></p>
{% endfor %}"""


def create_app():
    app = Flask(__name__)
    app.secret_key = "only for this exercise"
    notes = {
        1: {"owner": "bello", "text": "Speak to the owner about salaries"},
        2: {"owner": "ngozi", "text": "Order gloves"},
    }

    def my_note(number):
        """The note, if it exists and belongs to whoever is signed in. One place for the check, so nobody forgets it."""
        note = notes.get(number)
        if note is None or note["owner"] != session["user"]:
            abort(404)
        return note

    @app.before_request
    def must_be_signed_in():                # 5. edit did not send strangers to the login. Now no route can forget it
        if "user" not in session and request.endpoint != "become":
            return redirect("/login")

    @app.get("/as/<name>")
    def become(name):                       # a stand-in for a real login: leave it as it is
        session["user"] = name
        return redirect("/")

    @app.get("/")
    def home():
        mine = {n: note for n, note in notes.items() if note["owner"] == session["user"]}
        return render_template_string(HOME, notes=mine)                       # 1. was an f-string: a note could contain a script

    @app.get("/notes/<int:number>")
    def show(number):
        return render_template_string("<p>{{ text }}</p>", text=my_note(number)["text"])       # 2. no owner check, and a crash for unknown numbers

    @app.post("/notes")
    def add():
        number = max(notes, default=0) + 1
        notes[number] = {"owner": session["user"], "text": request.form.get("text", "")}       # 3. the form could choose the owner
        return redirect("/")

    @app.post("/notes/<int:number>/edit")
    def edit(number):
        my_note(number)["text"] = request.form.get("text", "")
        return redirect("/")

    @app.post("/notes/<int:number>/delete")                                    # 4. a link was enough to delete
    def delete(number):
        my_note(number)                                                        # 6. anybody could delete anything
        del notes[number]
        return redirect("/")

    return app

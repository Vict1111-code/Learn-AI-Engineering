from flask import Flask, abort, redirect, render_template_string, request, session


def create_app():
    app = Flask(__name__)
    app.secret_key = "only for this exercise"
    notes = {
        1: {"owner": "bello", "text": "Speak to the owner about salaries"},
        2: {"owner": "ngozi", "text": "Order gloves"},
    }

    @app.get("/as/<name>")
    def become(name):                       # a stand-in for a real login: leave it as it is
        session["user"] = name
        return redirect("/")

    @app.get("/")
    def home():
        if "user" not in session:
            return redirect("/login")
        mine = {n: note for n, note in notes.items() if note["owner"] == session["user"]}
        page = "<h1>My notes</h1>"
        for number, note in mine.items():
            page += f'<p><a href="/notes/{number}">{note["text"]}</a></p>'
        return page

    @app.get("/notes/<int:number>")
    def show(number):
        if "user" not in session:
            return redirect("/login")
        return render_template_string("<p>{{ text }}</p>", text=notes[number]["text"])

    @app.post("/notes")
    def add():
        if "user" not in session:
            return redirect("/login")
        number = max(notes, default=0) + 1
        notes[number] = {"owner": request.form.get("owner", session["user"]), "text": request.form.get("text", "")}
        return redirect("/")

    @app.post("/notes/<int:number>/edit")
    def edit(number):
        if number not in notes or notes[number]["owner"] != session.get("user"):
            abort(404)
        notes[number]["text"] = request.form.get("text", "")
        return redirect("/")

    @app.route("/notes/<int:number>/delete", methods=["GET", "POST"])
    def delete(number):
        if "user" not in session:
            return redirect("/login")
        notes.pop(number, None)
        return redirect("/")

    return app

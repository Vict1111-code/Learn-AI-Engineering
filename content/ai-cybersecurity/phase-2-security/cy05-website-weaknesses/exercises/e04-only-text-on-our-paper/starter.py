import json

from flask import Flask, request


def create_app(people):
    """people: {"ngozi": {"motto": "...", "website": "..."}}"""
    app = Flask(__name__)

    @app.get("/p/<name>")
    def person(name):
        if name not in people:
            return f"<p>There is nobody called {name}.</p>", 404
        p = people[name]
        data = json.dumps({"name": name, "motto": p["motto"]})
        return (f"<h1>{name}</h1><p>{p['motto']}</p><p><a href={p['website']}>{p['website']}</a></p>"
                f"<script>const person = {data};</script>")

    @app.get("/find")
    def find():
        q = request.args.get("q", "")
        page = f"<form><input name=q value={q}></form>"
        for name in people:
            if q in name:
                page += f"<li>{name}</li>"
        return page

    return app

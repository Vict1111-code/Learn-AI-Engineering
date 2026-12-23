from flask import Flask, request


def create_app():
    app = Flask(__name__)
    messages = []

    @app.route("/", methods=["GET", "POST"])
    def home():
        if request.method == "POST":
            messages.append((request.form["name"], request.form["message"]))
        page = '<form method="post"><input name="name"><textarea name="message"></textarea><button>Send</button></form>'
        for name, message in messages:
            page += f"<p><b>{name}</b>: {message}</p>"
        return page

    return app

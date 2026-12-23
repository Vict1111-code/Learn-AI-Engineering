from flask import Flask, redirect, render_template_string, request, session


def create_app(password_ok):
    app = Flask(__name__)
    app.secret_key = "secret"

    @app.get("/")
    def home():
        return "Signed in as nobody"

    return app

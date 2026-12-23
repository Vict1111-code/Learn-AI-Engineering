import pytest
from flask import Flask, abort, redirect, session
from solution import check_doors

BOTH = {"nurse", "manager"}
ALL = BOTH | {"nobody"}
TABLE = {"GET /login": ALL, "GET /": BOTH, "GET /bookings/<int:number>": BOTH, "POST /bookings/<int:number>/delete": {"manager"}, "POST /logout": BOTH}
VALUES = {"number": 7}


def make(change=None):
    app = Flask(__name__)
    app.secret_key = "test"
    log = []

    def need(*roles):
        if "role" not in session:
            return redirect("/login?next=/")
        if session["role"] not in roles:
            abort(403)

    @app.get("/login")
    def login():
        return "form"

    @app.get("/")
    def home():
        return need("nurse", "manager") or "home"

    @app.get("/bookings/<int:number>")
    def booking(number):
        log.append(number)
        return need("nurse", "manager") or ("one" if number == 7 else abort(404))

    @app.post("/bookings/<int:number>/delete")
    def delete(number):
        return need("manager") or redirect("/")

    @app.post("/logout")
    def logout():
        answer = need("nurse", "manager")
        session.clear()
        return answer or redirect("/")

    if change:
        change(app, need)

    def client_for(role):
        c = app.test_client()
        if role != "nobody":
            with c.session_transaction() as s:
                s["role"] = role
        return c
    app.log = log
    return app, client_for


def check(change=None, table=TABLE):
    app, client_for = make(change)
    return check_doors(app, table, client_for, VALUES)


def test_everything_is_right():
    assert check() == []


def test_a_forgotten_door_is_found_and_not_opened():
    opened = []

    def change(app, need):
        @app.route("/export", methods=["GET", "DELETE"])
        def export():
            opened.append(1)
            return "everything"
    assert check(change) == ["DELETE /export: not in the table", "GET /export: not in the table"]
    assert not opened, "do not try out a door that is not in the table"


def test_open_for_the_wrong_people():
    def change(app, need):
        app.add_url_rule("/salaries", "salaries", lambda: need("nurse", "manager") or "list")
        app.add_url_rule("/backup", "backup", lambda: "all")
    table = {**TABLE, "GET /salaries": {"manager"}, "GET /backup": {"manager"}}
    assert check(change, table) == ["GET /backup: open for nobody", "GET /backup: open for nurse", "GET /salaries: open for nurse"]


def test_closed_for_the_right_people():
    assert check(table={**TABLE, "POST /bookings/<int:number>/delete": BOTH}) == ["POST /bookings/<int:number>/delete: closed for nurse"]


def test_a_redirect_to_the_login_is_closed_and_another_redirect_is_open():
    assert check(table={**TABLE, "GET /": ALL}) == ["GET /: closed for nobody"]
    assert check(table={**TABLE, "POST /bookings/<int:number>/delete": set()}) == ["POST /bookings/<int:number>/delete: open for manager"]


def test_a_door_that_does_not_exist():
    assert check(table={**TABLE, "GET /old": {"manager"}, "POST /": BOTH}) == ["GET /old: does not exist", "POST /: does not exist"]


def test_values_are_used():
    app, client_for = make()
    check_doors(app, TABLE, client_for, VALUES)
    assert set(app.log) == {7}


def test_several_problems_are_sorted():
    def change(app, need):
        app.add_url_rule("/z", "z", lambda: "z")
        app.add_url_rule("/a", "a", lambda: "a")
    assert check(change) == ["GET /a: not in the table", "GET /z: not in the table"]


def test_the_table_is_not_changed():
    table = {k: set(v) for k, v in TABLE.items()}
    check(table=table)
    assert table == TABLE

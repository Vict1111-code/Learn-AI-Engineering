"""One test for each finding. Red for the old site, green for the repaired one.

    python3 -m pytest -q test_security.py
    BOOKING_APP=original python3 -m pytest -q test_security.py
"""
import importlib
import io
import os
import re

import pytest

from test_works import PASSWORD, PNG, post, sign_in

NEW = "every monday it rains"


class Clock:
    now = 1_800_000_000

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def app(tmp_path, clock):
    module = importlib.import_module(os.environ.get("BOOKING_APP", "app"))
    site = module.create_app(str(tmp_path / "t.db"), str(tmp_path / "uploads"), clock=clock)
    site.config["PROPAGATE_EXCEPTIONS"] = False
    return site


def reset_link(app, name="ngozi"):
    post(app.test_client(), "/forgot", {"name": name}, form="/forgot")
    return app.mails[-1][1]


def use(app, link, password=NEW):
    return post(app.test_client(), "/reset", {"token": link.split("token=")[1], "password": password}, form=link)


def test_the_list_is_only_for_managers_who_are_signed_in(app):
    assert app.test_client().get("/export").status_code == 302
    assert sign_in(app, "ngozi").get("/export").status_code == 403
    assert "Bola Ade" not in sign_in(app, "bello").get("/export").text


def test_the_other_house_does_not_exist(app):
    c = sign_in(app, "ngozi")
    assert c.get("/bookings/3").status_code == 404
    assert post(c, "/bookings/3/change", {"day": "x", "note": "x"}).status_code == 404
    assert "result of the test" in sign_in(app, "amina").get("/").text


def test_a_nurse_cannot_delete(app):
    c = sign_in(app, "ngozi")
    assert post(c, "/bookings/1/delete").status_code == 403
    assert "Ada Obi" in c.get("/").text


def test_opening_a_link_deletes_nothing(app):
    c = sign_in(app, "bello")
    c.get("/bookings/1/delete")
    assert "Ada Obi" in c.get("/").text


def test_nobody_gives_herself_another_role_or_house(app):
    c = sign_in(app, "ngozi")
    post(c, "/me", {"phone": "1", "website": "", "role": "manager", "house": "south"}, form="/me")
    assert "ngozi (nurse, north)" in c.get("/").text


def test_a_name_with_an_apostrophe_can_be_found(app):
    c = sign_in(app, "ngozi")
    post(c, "/bookings", {"patient": "Mrs. O'Brien", "day": "2027-03-01", "note": ""})
    answer = c.get("/", query_string={"q": "O'Brien"})
    assert answer.status_code == 200 and "Brien" in answer.text and "Ada Obi" not in answer.text


def test_an_unknown_order_has_no_effect(app):
    c = sign_in(app, "ngozi")
    normal, other = c.get("/?sort=day").text, c.get("/", query_string={"sort": "length(patient)"}).text
    assert normal.index("Ada Obi") < normal.index("Okoro") and other.index("Ada Obi") < other.index("Okoro")
    assert c.get("/?sort=nonsense").status_code == 200


def test_a_note_is_only_text(app):
    c = sign_in(app, "ngozi")
    post(c, "/bookings", {"patient": "Test", "day": "2027-03-01", "note": "<i>hello</i>"})
    page = c.get("/").text
    assert "<i>" not in page and "&lt;i&gt;hello" in page


def test_the_search_stays_inside_its_field(app):
    page = sign_in(app, "ngozi").get("/", query_string={"q": "x class=marker"}).text
    assert 'value="x class=marker"' in page


def test_a_website_begins_with_http(app):
    c = sign_in(app, "ngozi")
    assert post(c, "/me", {"phone": "", "website": "data:text/plain,hello"}, form="/me").status_code == 400


def send_card(client, data, name="card.png"):
    return post(client, "/me/card", {"card": (io.BytesIO(data), name)}, form="/me", content_type="multipart/form-data")


def test_a_page_is_not_a_card(app):
    assert send_card(sign_in(app, "ngozi"), b"<h1>I am a page</h1>").status_code == 400


def test_a_card_is_private(app):
    c = sign_in(app, "ngozi")
    send_card(c, PNG)
    link = re.search(r'href="(/cards/[^"]+)"', c.get("/me").text)[1]
    assert sign_in(app, "bello").get(link).status_code == 200
    assert sign_in(app, "chuka").get(link).status_code == 404
    assert app.test_client().get(link).status_code == 302


def test_a_card_does_not_replace_another_one(app):
    a, b = sign_in(app, "ngozi"), sign_in(app, "chuka")
    send_card(a, PNG + b"a")
    send_card(b, PNG + b"b")
    assert a.get(re.search(r'href="(/cards/[^"]+)"', a.get("/me").text)[1]).data == PNG + b"a"


def test_the_login_does_not_tell_who_works_here(app):
    a, b = (post(app.test_client(), "/login", {"name": n, "password": "x"}, form="/login") for n in ("ngozi", "nobody"))
    alert = r'role="alert">([^<]+)<'
    assert a.status_code == b.status_code and re.search(alert, a.text)[1] == re.search(alert, b.text)[1]


def test_five_wrong_attempts_and_then_a_pause(app, clock):
    def attempt(password):
        return post(app.test_client(), "/login", {"name": "ngozi", "password": password}, form="/login").status_code
    assert [attempt("x") for _ in range(6)] == [401] * 5 + [429] and attempt(PASSWORD) == 429
    clock.now += 301
    assert attempt(PASSWORD) == 302


def test_the_login_does_not_send_people_away(app):
    answer = post(app.test_client(), "/login", {"name": "ngozi", "password": PASSWORD, "next": "https://example.org/"}, form="/login")
    assert answer.headers["Location"] == "/"


def test_a_reset_link_cannot_be_guessed(app):
    assert reset_link(app) != reset_link(app)


def test_a_reset_link_works_once_and_not_for_ever(app, clock):
    link = reset_link(app)
    assert use(app, link).status_code == 302 and use(app, link, "another long password").status_code == 400
    link = reset_link(app)
    clock.now += 1801
    assert use(app, link).status_code == 400


def test_a_new_password_ends_old_visits(app):
    old = sign_in(app, "ngozi")
    use(app, reset_link(app))
    assert old.get("/").status_code == 302


def test_a_form_from_elsewhere_changes_nothing(app):
    c = sign_in(app, "ngozi")
    assert c.post("/bookings", data={"patient": "Nobody", "day": "2027-03-01", "note": ""}).status_code == 400
    assert "Nobody" not in c.get("/").text


def test_an_error_shows_no_details(app, tmp_path):
    import sqlite3
    c = sign_in(app, "ngozi")
    db = sqlite3.connect(tmp_path / "t.db")
    db.execute("DROP TABLE bookings")
    db.commit()
    db.close()
    answer = c.get("/")
    assert answer.status_code == 500 and "Traceback" not in answer.text and "bookings" not in answer.text


def test_the_key_is_not_in_the_code(tmp_path):
    module = importlib.import_module(os.environ.get("BOOKING_APP", "app"))
    a, b = (module.create_app(str(tmp_path / f"{n}.db"), str(tmp_path / n)).secret_key for n in "ab")
    assert a != b


def test_every_answer_has_the_headers(app):
    for address in ("/login", "/does/not/exist"):
        headers = app.test_client().get(address).headers
        assert "default-src 'self'" in headers["Content-Security-Policy"] and headers["X-Content-Type-Options"] == "nosniff"

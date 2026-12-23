"""Everything that the clinic needs every day. These tests are green for the old site, and they must stay green after your repair.

    python3 -m pytest -q test_works.py                          tests your app.py
    BOOKING_APP=original python3 -m pytest -q test_works.py     tests the old site
"""
import importlib
import io
import os
import re

import pytest

PASSWORD = "four tired goats sing"
PNG = bytes.fromhex("89504e470d0a1a0a") + b"a small picture"


@pytest.fixture
def app(tmp_path):
    module = importlib.import_module(os.environ.get("BOOKING_APP", "app"))
    return module.create_app(str(tmp_path / "t.db"), str(tmp_path / "uploads"))


def post(client, address, data=None, form="/", **more):
    """Fills in one of our own forms: first opens the page with the form, and takes the hidden field csrf from it, if there is one."""
    found = re.search(r'name="csrf" value="([^"]+)"', client.get(form).text)
    return client.post(address, data={**(data or {}), **({"csrf": found[1]} if found else {})}, **more)


def sign_in(app, name, password=PASSWORD):
    client = app.test_client()
    answer = post(client, "/login", {"name": name, "password": password}, form="/login")
    assert answer.status_code == 302, "could not sign in"
    return client


def test_the_list_shows_my_own_house(app):
    page = sign_in(app, "ngozi").get("/").text
    assert "Ada Obi" in page and "Mr. Okoro" in page and "Bola Ade" not in page


def test_search_and_sort(app):
    c = sign_in(app, "ngozi")
    page = c.get("/?q=oko").text
    assert "Mr. Okoro" in page and "Ada Obi" not in page
    page = c.get("/?sort=patient").text
    assert page.index("Ada Obi") < page.index("Mr. Okoro")


def test_new_booking(app):
    c = sign_in(app, "ngozi")
    assert post(c, "/bookings", {"patient": "Tunde Bakare", "day": "2027-01-20", "note": "brings his mother"}).status_code == 302
    assert "Tunde Bakare" in c.get("/").text and "brings his mother" in c.get("/").text


def test_change_a_booking(app):
    c = sign_in(app, "ngozi")
    assert "first visit" in c.get("/bookings/1").text
    assert post(c, "/bookings/1/change", {"day": "2027-02-01", "note": "second visit"}, form="/bookings/1").status_code == 302
    page = c.get("/bookings/1").text
    assert "second visit" in page and "2027-02-01" in page


def test_a_manager_deletes(app):
    c = sign_in(app, "bello")
    assert post(c, "/bookings/1/delete", form="/bookings/1").status_code == 302
    assert "Ada Obi" not in c.get("/").text and c.get("/bookings/1").status_code == 404


def test_a_manager_exports(app):
    answer = sign_in(app, "bello").get("/export")
    assert answer.mimetype == "text/csv" and "Ada Obi,2027-01-11,first visit" in answer.text


def test_my_page(app):
    c = sign_in(app, "ngozi")
    assert post(c, "/me", {"phone": "0803 000", "website": "https://ngozi.example"}, form="/me").status_code == 302
    page = c.get("/me").text
    assert "0803 000" in page and 'href="https://ngozi.example"' in page


def test_my_card(app):
    c = sign_in(app, "ngozi")
    assert post(c, "/me/card", {"card": (io.BytesIO(PNG), "card.png")}, form="/me", content_type="multipart/form-data").status_code == 302
    link = re.search(r'href="(/cards/[^"]+)"', c.get("/me").text)[1]
    assert c.get(link).data == PNG


def test_forgotten_password(app):
    c = app.test_client()
    assert post(c, "/forgot", {"name": "ngozi"}, form="/forgot").status_code == 200
    name, link = app.mails[-1]
    assert name == "ngozi" and c.get(link).status_code == 200
    assert post(c, "/reset", {"token": link.split("token=")[1], "password": "every monday it rains"}, form=link).status_code == 302
    sign_in(app, "ngozi", "every monday it rains")


def test_sign_out(app):
    c = sign_in(app, "ngozi")
    post(c, "/logout")
    assert c.get("/").headers["Location"].startswith("/login")

from urllib.parse import urlencode

import pytest
from solution import exposed, stages


def p(protocol, info, body=""):
    return {"protocol": protocol, "info": info, "body": body}


def form(info="POST /login HTTP/1.1", **fields):
    return p("HTTP", info, urlencode(fields).encode().hex())


# the real recordings from the lesson
PLAIN = [
    p("TCP", "54872 → 5000 [SYN] Seq=0"), p("TCP", "5000 → 54872 [SYN, ACK] Seq=0"), p("TCP", "54872 → 5000 [ACK] Seq=1"),
    p("HTTP", "POST /signup HTTP/1.1", "6e616d653d6e676f7a692670617373776f72643d666f75722b74697265642b676f6174732b73696e67"),
    p("TCP", "5000 → 54872 [ACK] Seq=1"), p("TCP", "HTTP/1.1 302 FOUND  [TCP segment of a reassembled PDU]"), p("HTTP", "HTTP/1.1 302 FOUND  (text/html)"),
    p("TCP", "54872 → 5000 [FIN, ACK] Seq=195"), p("TCP", "5000 → 54872 [FIN, ACK] Seq=421"), p("TCP", "54872 → 5000 [ACK] Seq=196"),
]
TLS = [
    p("DNS", "Standard query A notes.example"), p("DNS", "Standard query response A 203.0.113.5"),
    p("TCP", "55680 → 5444 [SYN]"), p("TCP", "5444 → 55680 [SYN, ACK]"), p("TCP", "55680 → 5444 [ACK]"),
    p("TLSv1", "Client Hello (SNI=notes.example)"), p("TLSv1.3", "Server Hello, Change Cipher Spec, Application Data"), p("TCP", "55680 → 5444 [ACK]"),
    p("TLSv1.3", "Change Cipher Spec, Application Data"), p("TLSv1.3", "Application Data"), p("TLSv1.3", "Application Data"), p("TCP", "55680 → 5444 [FIN, ACK]"),
]


def test_the_story_without_encryption():
    assert stages(PLAIN) == ["greeting", "request", "answer", "goodbye"]


def test_the_story_with_encryption():
    assert stages(TLS) == ["name lookup", "greeting", "agree on a secret", "secret talk", "goodbye"]


def test_a_stage_can_come_back():
    talk = [form(), p("HTTP", "HTTP/1.1 200 OK"), p("HTTP", "GET /style.css HTTP/1.1"), p("HTTP", "HTTP/1.1 200 OK")]
    assert stages(talk) == ["request", "answer", "request", "answer"]


def test_a_closed_door():
    assert stages([p("TCP", "1 → 2 [SYN]"), p("TCP", "2 → 1 [RST, ACK]")]) == ["greeting", "goodbye"]


def test_unknown_things_are_ignored():
    assert stages([p("ARP", "Who has 192.168.1.1?"), p("TCP", "1 → 2 [ACK]")]) == [] and stages([]) == []


def test_the_password_of_the_recording_is_found_and_not_shown():
    got = exposed(PLAIN)
    assert got == [("POST /signup HTTP/1.1", "password")]
    assert "goats" not in str(got)


def test_nothing_is_exposed_with_encryption():
    assert exposed(TLS) == []


@pytest.mark.parametrize("field", ["password", "Passwort", "user_pass", "PIN", "csrf_token", "client-secret"])
def test_names_of_secrets(field):
    assert exposed([form(**{field: "x1y2"})]) == [("POST /login HTTP/1.1", field)]


def test_harmless_and_empty_fields():
    assert exposed([form(name="ada", colour="red"), form(password="")]) == []


def test_several_in_order():
    assert exposed([form("POST /a HTTP/1.1", token="1", name="n", pin="2"), form("POST /b HTTP/1.1", password="3")]) == [
        ("POST /a HTTP/1.1", "token"), ("POST /a HTTP/1.1", "pin"), ("POST /b HTTP/1.1", "password")]


def test_damaged_bodies_do_not_stop_the_work():
    assert exposed([p("HTTP", "POST /x HTTP/1.1", "zz"), p("HTTP", "POST /y HTTP/1.1", "ff0"), p("HTTP", "POST /z HTTP/1.1", "fffe"), form(password="a")]) == [("POST /login HTTP/1.1", "password")]

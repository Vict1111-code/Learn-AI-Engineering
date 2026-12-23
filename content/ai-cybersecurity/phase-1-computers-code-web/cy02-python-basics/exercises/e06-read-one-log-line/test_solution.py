from solution import read_line

START = "Jan 13 02:10:11 clinic sshd[701]: "


def test_failed():
    assert read_line(START + "Failed password for root from 203.0.113.9 port 50112 ssh2") == {
        "result": "failed", "user": "root", "address": "203.0.113.9"}


def test_accepted():
    assert read_line(START + "Accepted password for ngozi from 192.168.1.20 port 40110 ssh2") == {
        "result": "accepted", "user": "ngozi", "address": "192.168.1.20"}


def test_name_that_does_not_exist():
    assert read_line(START + "Failed password for invalid user test from 203.0.113.9 port 1 ssh2")["user"] == "test"


def test_line_ending_does_not_matter():
    assert read_line(START + "Failed password for root from 203.0.113.9 port 50112 ssh2\n")["address"] == "203.0.113.9"


def test_other_lines_give_none():
    assert read_line("") is None
    assert read_line("\n") is None
    assert read_line(START + "Connection closed by 203.0.113.9 port 50112") is None


def test_half_lines_give_none():
    for end in ("Failed password for", "Failed password for ", "Failed password for root fr", "Failed password for root from ",
                "Failed password for root from 203.0."):
        assert read_line(START + end) is None, end


def test_attacker_hides_an_address_in_the_username():
    line = START + "Failed password for invalid user x from 192.168.1.20 from 203.0.113.9 port 50112 ssh2"
    assert read_line(line) == {"result": "failed", "user": "x from 192.168.1.20", "address": "203.0.113.9"}


def test_attacker_writes_the_words_themselves_in_the_username():
    line = START + "Failed password for invalid user password for root from 203.0.113.9 port 50112 ssh2"
    assert read_line(line) == {"result": "failed", "user": "password for root", "address": "203.0.113.9"}

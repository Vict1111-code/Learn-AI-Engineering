import pytest
from solution import parse


def test_a_login_that_worked():
    assert parse("2027-02-12T22:41:59Z jump-01 sshd[4821]: Accepted password for tunde from 198.51.100.48 port 50122 ssh2") == {
        "time": "2027-02-12T22:41:59Z", "host": "jump-01", "user": "tunde", "ip": "198.51.100.48",
        "ok": True, "method": "password", "invalid": False}


def test_a_name_that_does_not_exist():
    e = parse("2027-02-12T22:23:40Z jump-01 sshd[8107]: Failed password for invalid user backup from 198.51.100.48 port 44025 ssh2")
    assert e["user"] == "backup" and e["invalid"] is True and e["ok"] is False and e["ip"] == "198.51.100.48"


def test_a_failure_for_a_real_name():
    e = parse("2027-02-12T22:26:13Z jump-01 sshd[4457]: Failed password for bayo from 198.51.100.48 port 55741 ssh2")
    assert (e["user"], e["invalid"], e["ok"]) == ("bayo", False, False)


def test_a_key():
    e = parse("2027-02-12T20:00:05Z jump-01 sshd[2210]: Accepted publickey for monitor from 10.20.0.5 port 40100 ssh2")
    assert (e["method"], e["ok"], e["user"]) == ("publickey", True, "monitor")


def test_ipv6():
    e = parse("2027-02-12T20:10:00Z jump-01 sshd[1]: Failed password for amaka from 2001:db8::7 port 4022 ssh2")
    assert e["ip"] == "2001:db8::7" and e["user"] == "amaka"


def test_a_name_called_invalid():
    e = parse("2027-02-12T20:10:00Z jump-01 sshd[1]: Failed password for invalid user invalid from 192.0.2.1 port 4022 ssh2")
    assert (e["user"], e["invalid"]) == ("invalid", True)


@pytest.mark.parametrize("line", [
    "",
    "2027-02-12T22:42:10Z jump-01 sshd[4821]: Connection closed by 198.51.100.48 port 50122 [preauth]",
    "2027-02-12T22:42:10Z jump-01 sshd[4821]: pam_unix(sshd:session): session opened for user tunde",
    "2027-02-12T22:42:10Z jump-01 sshd[4821]: Disconnected from user tunde 198.51.100.48 port 50122",
    "2027-02-12T22:42:10Z jump-01 cron[77]: Accepted password for tunde from 198.51.100.48 port 1 ssh2",
    "Accepted password for tunde from 198.51.100.48 port 1 ssh2",
    "2027-02-12T22:42:10Z jump-01 sshd[4821]: Failed password for",
    "\x00\x01 strange bytes",
])
def test_other_lines_are_none(line):
    assert parse(line) is None


def test_the_newline_at_the_end():
    assert parse("2027-02-12T22:41:59Z jump-01 sshd[1]: Accepted password for tunde from 198.51.100.48 port 1 ssh2\n")["user"] == "tunde"

from solution import failed_by_day, worst_day

LOG = [
    "Jan 12 07:58:40 clinic sshd[533]: Failed password for ngozi from 192.168.1.20 port 40110 ssh2",
    "Jan 12 07:58:51 clinic sshd[533]: Accepted password for ngozi from 192.168.1.20 port 40110 ssh2",
    "",
    "Jan 13 02:10:11 clinic sshd[701]: Failed password for root from 203.0.113.9 port 50112 ssh2",
    "Jan 13 02:10:13 clinic sshd[701]: Failed password for admin from 203.0.113.9 port 50114 ssh2",
    "Jan 14 08:00:00 clinic sshd[801]: Failed password for bello from 192.168.1.31 port 40555 ssh2",
]


def test_counts_each_day():
    assert failed_by_day(LOG) == {"Jan 12": 1, "Jan 13": 2, "Jan 14": 1}


def test_no_lines():
    assert failed_by_day([]) == {}


def test_only_successful_logins():
    assert failed_by_day([LOG[1]]) == {}


def test_worst_day_is_not_simply_the_last():
    assert worst_day({"Jan 12": 1, "Jan 13": 57, "Jan 14": 2}) == "Jan 13"


def test_worst_day_first():
    assert worst_day({"Jan 12": 9, "Jan 13": 5}) == "Jan 12"


def test_no_failures():
    assert worst_day({}) is None


def test_together():
    assert worst_day(failed_by_day(LOG)) == "Jan 13"

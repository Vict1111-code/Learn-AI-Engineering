from logreader import duration, read_line, summarise, verdict


def test_verdict_edge():
    assert verdict(5, True) == "ACT NOW"


def test_verdict_below():
    assert verdict(4, True) == "ok"


def test_half_line():
    assert read_line("Jan 20 02:27:41 c sshd[1]: Failed password for root fr") is None


def test_trick():
    assert read_line("Jan 20 02:27:41 c sshd[1]: Failed password for x from 10.0.0.1 from 10.0.0.2 port 1 ssh2")["address"] == "10.0.0.2"


def test_nothing():
    assert summarise([]) == {}


def test_duration():
    assert duration(138) == "2 min 18 s"

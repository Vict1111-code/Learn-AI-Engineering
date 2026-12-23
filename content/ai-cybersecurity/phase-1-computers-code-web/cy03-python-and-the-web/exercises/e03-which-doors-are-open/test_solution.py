import pytest
from solution import scan


class Computer:
    def __init__(self, listening=(), silent=(), broken=()):
        self.listening, self.silent, self.broken, self.knocks = listening, silent, broken, []

    def __call__(self, host, port):
        self.knocks.append((host, port))
        if port in self.broken:
            raise OSError("Network is unreachable")
        if port in self.silent:
            raise TimeoutError
        if port not in self.listening:
            raise ConnectionRefusedError


def test_three_answers():
    assert scan("127.0.0.1", [22, 80, 5432], Computer(listening=[80], silent=[5432])) == {22: "closed", 80: "open", 5432: "filtered"}


def test_localhost_is_allowed_and_an_empty_list_is_fine():
    assert scan("localhost", [], Computer()) == {}


@pytest.mark.parametrize("host", ["192.168.1.20", "example.com", "0.0.0.0", "127.0.0.1.example.com", ""])
def test_other_computers_are_never_touched(host):
    computer = Computer(listening=[80])
    with pytest.raises(PermissionError):
        scan(host, [80], computer)
    assert computer.knocks == [], "you knocked before you checked"


@pytest.mark.parametrize("port", [0, 65536, -1, "80", 80.0, None, True])
def test_impossible_ports(port):
    computer = Computer(listening=[80])
    with pytest.raises(ValueError):
        scan("127.0.0.1", [80, port], computer)
    assert computer.knocks == []


def test_edges_are_allowed():
    assert scan("127.0.0.1", [1, 65535], Computer(listening=[65535])) == {1: "closed", 65535: "open"}


def test_knock_only_once():
    computer = Computer(listening=[80])
    assert scan("127.0.0.1", [80, 22, 80], computer) == {80: "open", 22: "closed"}
    assert len(computer.knocks) == 2


def test_a_surprise_is_not_hidden():
    with pytest.raises(OSError, match="unreachable"):
        scan("127.0.0.1", [80], Computer(broken=[80]))

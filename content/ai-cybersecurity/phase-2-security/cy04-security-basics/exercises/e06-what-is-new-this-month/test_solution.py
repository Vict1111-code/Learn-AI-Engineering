import pytest
from solution import compare, open_ports


def port(number, state="open", service='<service name="http" method="table" conf="3"/>', protocol="tcp"):
    return f'<port protocol="{protocol}" portid="{number}"><state state="{state}" reason="syn-ack"/>{service}</port>'


def scan(*hosts):
    body = "".join(f'<host><status state="up"/>{address}<ports>{"".join(ports)}</ports></host>' for address, *ports in hosts)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE nmaprun>\n<nmaprun scanner="nmap" start="1798039287">{body}<runstats/></nmaprun>'.replace(' encoding="UTF-8"', "")


A = '<address addr="192.168.1.20" addrtype="ipv4"/>'
KEY = ("192.168.1.20", "5000/tcp")


def test_only_open_ports():
    got = open_ports(scan((A, port(22, "closed"), port(80), port(443, "filtered"), port(8080, "open|filtered"))))
    assert got == {("192.168.1.20", "80/tcp"): "http?"}


@pytest.mark.parametrize("service,name", [
    ('<service name="upnp" method="table" conf="3"/>', "upnp?"),
    ('<service name="ssh" product="OpenSSH" version="9.6p1" method="probed" conf="10"/>', "OpenSSH 9.6p1"),
    ('<service name="http" product="uvicorn" method="probed" conf="10"/>', "uvicorn"),
    ('<service name="http" method="probed" conf="10"/>', "http"),
    ('<service name="http"/>', "http?"),
    ('<service method="table"/>', "unknown?"),
    ("", "unknown?"),
])
def test_names_say_how_sure_we_are(service, name):
    assert open_ports(scan((A, port(5000, service=service)))) == {KEY: name}


def test_the_other_computer_cannot_write_our_report():
    evil = '<service name="http" product="Apache&#10;192.168.1.20 22/tcp nothing to report" version="2&#9;x" method="probed"/>'
    name = open_ports(scan((A, port(5000, service=evil))))[KEY]
    assert "\n" not in name and "\t" not in name and name.startswith("Apache 192.168.1.20")


def test_hardware_addresses_are_not_used():
    mac = '<address addr="02:42:AC:11:00:02" addrtype="mac" vendor="x"/>'
    assert list(open_ports(scan((mac + A, port(5000))))) == [KEY] == list(open_ports(scan((A + mac, port(5000)))))


def test_tcp_and_udp_and_two_computers():
    got = open_ports(scan((A, port(53), port(53, protocol="udp")), ('<address addr="fe80::1" addrtype="ipv6"/>', port(53))))
    assert set(got) == {("192.168.1.20", "53/tcp"), ("192.168.1.20", "53/udp"), ("fe80::1", "53/tcp")}


def test_nothing_open_is_an_answer():
    assert open_ports(scan((A, port(22, "closed")))) == {} == open_ports(scan())


@pytest.mark.parametrize("text", ["", "PORT STATE SERVICE", "<nmaprun><host>", "<html><body>Error</body></html>"])
def test_wrong_files_are_loud(text):
    with pytest.raises(ValueError) as problem:
        open_ports(text)
    assert type(problem.value) is ValueError or "Nmap" in str(problem.value) or "nmap" in str(problem.value), "say in your own words what is wrong"


def test_compare():
    before = {("10.0.0.1", "22/tcp"): "OpenSSH 9.6", ("10.0.0.1", "80/tcp"): "nginx 1.24", ("10.0.0.1", "21/tcp"): "ftp?"}
    after = {("10.0.0.1", "22/tcp"): "OpenSSH 9.6", ("10.0.0.1", "80/tcp"): "nginx 1.26", ("10.0.0.1", "3389/tcp"): "ms-wbt-server?"}
    assert compare(before, after) == [("gone", "10.0.0.1", "21/tcp", "ftp?"), ("changed", "10.0.0.1", "80/tcp", "nginx 1.26"), ("new", "10.0.0.1", "3389/tcp", "ms-wbt-server?")]


def test_order_is_numeric():
    after = {(a, p): "x" for a, p in [("192.168.1.20", "443/tcp"), ("fe80::1", "1/tcp"), ("192.168.1.9", "8080/tcp"), ("192.168.1.20", "80/tcp"), ("192.168.1.20", "80/udp")]}
    assert [c[1:3] for c in compare({}, after)] == [("192.168.1.9", "8080/tcp"), ("192.168.1.20", "80/tcp"), ("192.168.1.20", "80/udp"), ("192.168.1.20", "443/tcp"), ("fe80::1", "1/tcp")]


def test_no_change():
    same = {("10.0.0.1", "22/tcp"): "ssh?"}
    assert compare(same, dict(same)) == [] == compare({}, {})

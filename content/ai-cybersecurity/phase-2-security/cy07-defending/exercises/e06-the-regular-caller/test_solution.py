import random

from solution import find_beacons

START = 1802473500.0


def tls(ts, src, sni, dst="198.51.100.23"):
    return {"id": f"net-{ts}", "ts": ts, "proto": "tls", "src": src, "dst": dst, "tls": {"sni": sni}}


def beacon(every=45, n=40, jitter=2.0, seed=1):
    r = random.Random(seed)
    return [tls(START + k * every + r.uniform(-jitter, jitter), "10.20.1.15", "cdn-upd4te.test") for k in range(n)]


def news(n=45, seed=2):
    r = random.Random(seed)
    return [tls(START + r.uniform(0, 8 * 3600), "10.20.0.31", "news.example", "93.184.216.34") for _ in range(n)]


BACKUP = [tls(START + 1800 * k, "10.20.1.15", "backup.kola.internal", "10.20.0.9") for k in range(16)]


def test_the_beacon():
    assert find_beacons(beacon()) == [{"src": "10.20.1.15", "sni": "cdn-upd4te.test", "every_seconds": 45, "calls": 40}]


def test_news_and_backup_are_not_beacons():
    assert find_beacons(news() + BACKUP) == []


def test_everything_together_in_any_order():
    records = beacon(every=90) + news() + BACKUP + [{"id": "d", "ts": START, "proto": "dns", "src": "10.20.1.15", "dst": "10.20.0.2", "dns": {"query": "x"}}]
    random.Random(3).shuffle(records)
    assert [(b["src"], b["sni"], b["every_seconds"]) for b in find_beacons(records)] == [("10.20.1.15", "cdn-upd4te.test", 90)]


def test_our_network_can_be_another_one():
    assert find_beacons(BACKUP, ours="192.168.0.0/16")[0]["sni"] == "backup.kola.internal"


def test_too_few_calls():
    assert find_beacons(beacon(n=9)) == [] and len(find_beacons(beacon(n=10))) == 1


def test_jitter():
    loose = beacon(every=60, jitter=20, seed=4)
    assert find_beacons(loose) == []
    assert len(find_beacons(loose, max_jitter=0.5)) == 1


def test_sorted_and_counted():
    a = [tls(START + 60 * k, "10.20.1.16", "b.example") for k in range(12)]
    b = [tls(START + 30 * k, "10.20.1.15", "z.example") for k in range(20)]
    c = [tls(START + 30 * k, "10.20.1.15", "a.example") for k in range(11)]
    assert [(x["src"], x["sni"], x["calls"]) for x in find_beacons(a + b + c)] == [
        ("10.20.1.15", "a.example", 11), ("10.20.1.15", "z.example", 20), ("10.20.1.16", "b.example", 12)]


def test_all_in_one_second_does_not_stop_the_program():
    assert find_beacons([tls(START, "10.20.1.15", "same.example") for _ in range(12)]) == []

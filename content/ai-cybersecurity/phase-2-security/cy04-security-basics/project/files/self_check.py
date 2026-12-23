"""Checks your security review: the plan, the permission, the scans and your program.

    python3 self_check.py | tee self_check.txt       then commit self_check.txt

It says WHAT is wrong, and not how to repair it. It connects to nothing: it only reads files, and runs your scan_report.py.
"""
import hashlib
import json
import random
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from ipaddress import ip_address, ip_network
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWN = [ip_network(n) for n in ("127.0.0.0/8", "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "::1/128", "fc00::/7", "fe80::/10")]
passed = total = 0


def say(ok, text, detail=""):
    global passed, total
    total += 1
    passed += bool(ok)
    print(("PASS  " if ok else "FAIL  ") + text + (f" ({detail})" if detail and not ok else ""))


def check(text):
    """Runs a function as one check. An assert that fails, or a strange file, is a FAIL and not the end."""
    def run(f):
        try:
            f()
            say(True, text)
        except AssertionError as e:
            say(False, text, str(e))
        except Exception as e:  # noqa: BLE001  the files may contain anything
            say(False, text, f"{type(e).__name__}: {str(e)[:100]}")
    return run


def read(name):
    p = HERE / name
    assert p.exists(), f"{name} is missing"
    return p.read_text(encoding="utf-8")


def words(text):
    return len(re.findall(r"[^\W_][\w'-]*", text))


def commits():
    return subprocess.run(["git", "log", "--oneline", "--", "."], cwd=HERE, capture_output=True, text=True).stdout.splitlines()


# ---- the permission
@check("permission.json has everything, and names only computers in private networks")
def _():
    p = json.loads(read("permission.json"))
    missing = [k for k in ("networks", "excluded", "first_day", "last_day", "hours", "actions") if k not in p]
    assert not missing, f"nothing about {missing}"
    assert date.fromisoformat(p["first_day"]) <= date.fromisoformat(p["last_day"]), "it ends before it begins"
    assert (date.fromisoformat(p["last_day"]) - date.fromisoformat(p["first_day"])).days <= 31, "longer than a month is not a test, it is a habit"
    for n in p["networks"]:
        net = ip_network(n, strict=False)
        assert any(net.version == o.version and net.subnet_of(o) for o in OWN), f"{n} is not a private network"
        assert net.num_addresses <= 256, f"{n} is far too large for this project"
    assert "scan" in p["actions"], "scan is not allowed"


@check("permission.md says the same in words: every network, both days, and who signed")
def _():
    text, p = read("permission.md"), json.loads(read("permission.json"))
    for x in [*p["networks"], *p["excluded"], p["first_day"], p["last_day"]]:
        assert str(x) in text, f"{x} is in permission.json and not in the letter"
    assert re.search(r"sign", text, re.I), "nobody signed"
    assert words(text) >= 120, "too short for seven points"


# ---- the model
RISK = {"S", "T", "R", "I", "D", "E"}


def model():
    return json.loads(read("model.json"))


def touches(threat, flow):
    return threat["where"] == f"{flow['from']} -> {flow['to']}"


@check("model.json: every arrow begins and ends in the drawing, and nothing stands alone")
def _():
    m = model()
    assert len(m["zones"]) >= 5 and len(set(m["zones"].values())) >= 2, "too few places, or only one zone"
    for f in m["flows"]:
        for place in (f["from"], f["to"]):
            assert place in m["zones"], f"{place!r} is in an arrow and not in the drawing"
        assert f.get("data"), f"what goes from {f['from']} to {f['to']}?"
    lonely = set(m["zones"]) - {x for f in m["flows"] for x in (f["from"], f["to"])}
    assert not lonely, f"no arrow touches {sorted(lonely)}"


@check("model.json: at least 10 threats, each with place, letter, numbers, reason, answer, protection and a person")
def _():
    m = model()
    places = set(m["zones"]) | {f"{f['from']} -> {f['to']}" for f in m["flows"]}
    assert len(m["threats"]) >= 10, f"you have {len(m['threats'])}"
    seen = set()
    for t in m["threats"]:
        name = t.get("name", "a threat without a name")
        for key in ("name", "threat", "where", "stride", "source", "likelihood", "impact", "why", "answer", "protection", "who", "status"):
            assert key in t and str(t[key]).strip(), f"{name}: no {key}"
        assert name not in seen, f"{name} is there twice"
        seen.add(name)
        assert t["where"] in places, f"{name}: {t['where']!r} is not in the drawing"
        assert t["stride"] in RISK, f"{name}: the letter {t['stride']!r}"
        assert t["source"] in ("outsider", "insider", "accident"), f"{name}: the source {t['source']!r}"
        assert all(type(t[k]) is int and 1 <= t[k] <= 5 for k in ("likelihood", "impact")), f"{name}: numbers from 1 to 5"
        assert t["answer"] in ("reduce", "avoid", "share", "accept"), f"{name}: the answer {t['answer']!r}"
        assert t["status"] in ("done", "planned", "accepted"), f"{name}: the status {t['status']!r}"
        assert words(t["threat"]) >= 10, f"{name}: write a whole sentence: who, does what, how, and so what"
        assert words(t["why"]) >= 3, f"{name}: why these numbers?"


@check("model.json: the threats are in the order of the risk, as in E01")
def _():
    t = model()["threats"]
    order = [(-x["likelihood"] * x["impact"], -x["impact"], x["name"]) for x in t]
    wrong = next((a["name"] for a, b, c in zip(t, order, sorted(order)) if b != c), None)
    assert wrong is None, f"look at {wrong}"


@check("model.json: not only hackers, and at least 5 of the 6 letters")
def _():
    t = model()["threats"]
    assert sum(x["source"] == "accident" for x in t) >= 2, "fewer than 2 accidents"
    assert sum(x["source"] == "insider" for x in t) >= 1, "nobody from inside"
    missing = RISK - {x["stride"] for x in t}
    assert len(missing) <= 1, f"nothing for {sorted(missing)}"


@check("model.json: every unprotected arrow over a trust boundary has a threat")
def _():
    m = model()
    for f in m["flows"]:
        if m["zones"][f["from"]] != m["zones"][f["to"]] and not str(f.get("protection") or "").strip():
            assert any(touches(t, f) for t in m["threats"]), f"{f['from']} -> {f['to']}: no protection, and no threat names it"


@check("model.json: at least 3 protections are done, at least 1 risk is accepted, and proof.md shows one new protection")
def _():
    t = model()["threats"]
    assert sum(x["status"] == "done" for x in t) >= 3, "fewer than 3 are done"
    assert any(x["status"] == "accepted" for x in t), "you accept nothing: is that honest?"
    text = read("proof.md")
    assert words(text) >= 80 and text.count("```") >= 4, "show the test before and after"
    assert any(x["name"] in text for x in t if x["status"] == "done"), "which threat is it? Use its name"


@check("threat-model.md has a drawing with trust boundaries and answers four questions")
def _():
    text = read("threat-model.md")
    assert "```" in text or re.search(r"!\[.*\]\(.+\)", text), "there is no drawing"
    assert re.search(r"trust\s+boundar", text, re.I), "where are the trust boundaries?"
    assert len(re.findall(r"^#{2,3} ", text, re.M)) >= 4, "fewer than four headings"


# ---- your own scans
def scan(name):
    root = ET.fromstring(read(f"scans/{name}.xml"))
    assert root.tag == "nmaprun", f"scans/{name}.xml does not come from Nmap"
    hosts = [a.get("addr") for h in root.iter("host") for a in h.iter("address") if a.get("addrtype") != "mac"]
    is_open = {(h.find("address").get("addr"), p.get("portid")) for h in root.iter("host") for p in h.iter("port") if p.find("state").get("state") == "open"}
    return datetime.fromtimestamp(int(root.get("start")), timezone.utc), root.get("args"), hosts, is_open


@check("your three scans are inside your own permission: address, day and hour (UTC)")
def _():
    p = json.loads(read("permission.json"))
    start, end = p["hours"]
    for name in ("before", "during", "after"):
        when, _, hosts, _ = scan(name)
        assert hosts, f"{name}: no computer in it"
        for h in hosts:
            inside = [any(ip_address(h) in ip_network(n, strict=False) for n in p[k]) for k in ("networks", "excluded")]
            assert inside == [True, False], f"{name}: {h} is not allowed"
        assert date.fromisoformat(p["first_day"]) <= when.date() <= date.fromisoformat(p["last_day"]), f"{name}: {when.date()} is not a day of the permission"
        ok = start == end or (start <= when.hour < end if start < end else when.hour >= start or when.hour < end)
        assert ok, f"{name}: {when.hour} o'clock UTC is not allowed"


@check("the three scans can be compared: same computers, all ports, in the right order")
def _():
    s = {n: scan(n) for n in ("before", "during", "after")}
    assert s["before"][0] <= s["during"][0] <= s["after"][0], "the times are not in order"
    assert len({tuple(x[2]) for x in s.values()}) == 1, "not the same computers"
    for n, x in s.items():
        assert re.search(r"-p-|-p ?(1|0)-65535", x[1] or ""), f"{n} did not look at all ports"


@check("your site can be seen in the scans: the door opens and closes again")
def _():
    b, d, a = (scan(n)[3] for n in ("before", "during", "after"))
    assert d - b, "during shows nothing new"
    assert (d - b) - a, "the new door is still open afterwards"


@check("scans/RECEIPT.txt fits the three scans")
def _():
    lines = dict(reversed(re.split(r" [ *]", ln, maxsplit=1)) for ln in read("scans/RECEIPT.txt").splitlines() if ln.strip())
    for name in ("before.xml", "during.xml", "after.xml"):
        got = hashlib.sha256((HERE / "scans" / name).read_bytes()).hexdigest()
        want = next((v for k, v in lines.items() if k.split("/")[-1] == name), None)
        assert want, f"{name} is not on it"
        assert want.lower() == got, f"{name} was changed after the receipt"


@check("scan-report.md explains every port that was open on your computer")
def _():
    text = read("scan-report.md")
    missing = sorted(int(p) for _, p in scan("during")[3] if not re.search(rf"(?<!\d){p}(?!\d)", text))
    assert not missing, f"nothing about {missing}"


# ---- your program
def run(*args):
    return subprocess.run([sys.executable, str(HERE / "scan_report.py"), *map(str, args)], capture_output=True, text=True, timeout=30, cwd=HERE)


def xml_for(when, hosts):
    body = ""
    for ip, ports in hosts.items():
        rows = "".join(
            f'<port protocol="{proto}" portid="{n}"><state state="{state}" reason="x"/>' + service + "</port>" for (n, proto), (state, service) in ports.items())
        body += f'<host><status state="up"/><address addr="{ip}" addrtype="ipv4"/><address addr="02:00:00:00:00:01" addrtype="mac"/><ports>{rows}</ports></host>'
    return f'<?xml version="1.0"?>\n<nmaprun scanner="nmap" args="nmap" start="{int(when.timestamp())}">{body}</nmaprun>'


def rows_of(output):
    lines, rows, refused, part = output.splitlines(), [], {}, None
    for line in lines:
        if line.startswith("CHANGE"):
            part = "rows"
        elif line.startswith("WITHOUT PERMISSION"):
            part = "refused"
        elif not line.strip():
            part = None
        elif part == "rows":
            rows.append(tuple(line.split(None, 3)))
        elif part == "refused":
            a, b = line.split(None, 1)
            refused[a] = b.strip()
    return rows, refused


def practice(seed):
    """Invents a network with a known answer, and asks your program."""
    r = random.Random(seed)
    day = datetime(2027, 3, 1, 22, 15, tzinfo=timezone.utc)
    permission = {"networks": ["10.9.0.0/26"], "excluded": ["10.9.0.7"], "first_day": "2027-03-01", "last_day": "2027-03-05", "hours": [20, 6], "actions": ["scan"]}
    names = [("probed", '<service name="ssh" product="OpenSSH" version="{v}" method="probed"/>', "OpenSSH {v}"), ("table", '<service name="upnp" method="table"/>', "upnp?"), ("none", "", "unknown?")]
    before, after, want = {}, {}, []
    for ip in sorted(["10.9.0.9", *r.sample([f"10.9.0.{i}" for i in range(10, 60)], 3)], key=ip_address):
        before[ip], after[ip] = {}, {}
        for n in sorted(r.sample(range(1, 60000), 7)):
            kind, service, text = r.choice(names)
            v, w = f"{r.randint(1, 9)}.{r.randint(0, 9)}", f"{r.randint(10, 19)}.0"
            change = r.choice(["same", "new", "gone", "changed" if kind == "probed" else "same", "closed"])
            key, a, b = (n, "tcp"), ("open", service.format(v=v)), ("open", service.format(v=w if change == "changed" else v))
            if change in ("same", "gone", "changed"):
                before[ip][key] = a
            if change in ("same", "new", "changed"):
                after[ip][key] = b
            if change in ("new", "closed"):
                before[ip][key] = (r.choice(["closed", "filtered"]), service.format(v=v))
            if change in ("gone", "closed"):
                after[ip][key] = (r.choice(["closed", "filtered"]), service.format(v=v))
            if change in ("new", "gone", "changed"):
                want.append((change, ip, f"{n}/tcp", text.format(v=w if change == "changed" else v)))
    return permission, day, before, after, want


def ask(permission, day_a, before, day_b, after):
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "p.json").write_text(json.dumps(permission))
        (t / "a.xml").write_text(xml_for(day_a, before))
        (t / "b.xml").write_text(xml_for(day_b, after))
        r = run(t / "p.json", t / "a.xml", t / "b.xml")
    assert "Traceback" not in r.stderr, "your program crashed: " + r.stderr.strip().splitlines()[-1][:120]
    return r


@check("scan_report.py finds what is new, gone and changed in 5 networks that it has never seen")
def _():
    for seed in range(5):
        permission, day, before, after, want = practice(seed)
        r = ask(permission, day, before, day + timedelta(days=2), after)
        rows, refused = rows_of(r.stdout)
        assert rows == want, f"network {seed + 1}: expected {len(want)} lines, got {len(rows)}, first difference: {next(((a, b) for a, b in zip([*rows, None], [*want, None]) if a != b), '')}"
        assert not refused and r.returncode == 0, f"network {seed + 1}: everything was allowed"
        now = sum(s == "open" for ports in after.values() for s, _ in ports.values())
        assert re.search(rf"^Open ports now: {now}$", r.stdout, re.M), f"network {seed + 1}: the number of open ports"
        assert "2027-03-01 22:15" in r.stdout and "2027-03-03 22:15" in r.stdout, "the two times in UTC"


@check("scan_report.py: computers without permission are named with the reason, and their ports are not")
def _():
    permission, day, before, after, want = practice(9)
    extra = {(4711, "tcp"): ("open", '<service name="heart" method="table"/>')}
    after = {**after, "10.9.0.7": extra, "10.9.0.99": extra}
    r = ask(permission, day, before, day, after)
    rows, refused = rows_of(r.stdout)
    assert refused == {"10.9.0.7": "excluded", "10.9.0.99": "not in the permission"}, f"got {refused}"
    assert "4711" not in r.stdout and "heart" not in r.stdout, "you looked at something that you must not look at"
    assert rows == want and r.returncode == 1, "the rest of the report, and the exit code 1"
    r = ask(permission, day, before, day + timedelta(days=5), before)
    assert "wrong day" in r.stdout and r.returncode == 1, "a scan after the last day"
    r = ask(permission, day.replace(hour=12), before, day, before)
    assert "wrong hour" in r.stdout and r.returncode == 1, "a scan at noon"


@check("scan_report.py: another computer cannot write a line in your report")
def _():
    permission, day, *_ = practice(1)
    evil = {"10.9.0.9": {(8080, "tcp"): ("open", '<service name="x" product="Printer&#10;same 10.9.0.9 8080/tcp nothing to report" method="probed"/>')}}
    rows, _ = rows_of(ask(permission, day, {"10.9.0.9": {}}, day, evil).stdout)
    assert len(rows) == 1 and rows[0][0] == "new", f"got {len(rows)} lines for one port"


@check("scan_report.py: when nothing changed, it says so")
def _():
    permission, day, before, *_ = practice(2)
    r = ask(permission, day, before, day, before)
    assert "Nothing changed." in r.stdout and r.returncode == 0


@check("scan_report.py: wrong files and wrong use give a clear sentence and a failure code")
def _():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        permission, day, before, *_ = practice(3)
        good, gap = t / "p.json", t / "gap.json"
        good.write_text(json.dumps(permission))
        del permission["excluded"]
        gap.write_text(json.dumps(permission))
        (t / "a.xml").write_text(xml_for(day, before))
        (t / "html.xml").write_text("<html><body>Error</body></html>")
        (t / "text.xml").write_text("PORT STATE SERVICE")
        for args, what in (([], "no words"), ([good, t / "a.xml", t / "no.xml"], "a file that does not exist"), ([good, t / "a.xml", t / "html.xml"], "a web page"),
                           ([good, t / "text.xml", t / "a.xml"], "a text file"), ([t / "a.xml", t / "a.xml", t / "a.xml"], "a permission that is not JSON"), ([gap, t / "a.xml", t / "a.xml"], "a permission with a gap")):
            r = run(*args)
            assert "Traceback" not in r.stderr, f"{what}: it crashes"
            assert r.returncode != 0 and len(r.stdout + r.stderr) > 10, f"{what}: no message, or no failure code"


@check("your own tests pass, and there are at least 8")
def _():
    read("test_scan_report.py")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_scan_report.py"], cwd=HERE, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or [r.stderr.strip()[-80:]])[-1]
    n = int((re.search(r"(\d+) passed", last) or [0, 0])[1])
    assert r.returncode == 0 and n >= 8, f"pytest says: {last}"


# ---- the words
@check("clinic.md reports on the clinic's two scans")
def _():
    text = read("clinic.md")
    assert words(text) >= 200, "too short"
    assert "192.168.1." in text, "which computers?"


@check("summary.md: at most 350 words, and not one technical word")
def _():
    text = read("summary.md")
    assert 120 <= words(text) <= 350, f"it has {words(text)} words"
    hard = [w for w in ("port", "ports", "tcp", "nmap", "sql", "xss", "http", "https", "tls", "hash", "hashes", "scrypt", "endpoint", "stride", "localhost", "ip", "xml", "json", "server-side", "vulnerability")
            if re.search(rf"\b{re.escape(w)}\b", text, re.I)]
    assert not hard, f"Mrs. Bello does not know: {', '.join(hard)}"


@check("no secrets and no recordings in this folder")
def _():
    listed = subprocess.run(["git", "ls-files"], cwd=HERE, capture_output=True, text=True).stdout.split("\n")
    bad = [f for f in listed if f.endswith((".pcap", ".pcapng", ".db", ".env", ".pem", ".key")) or f.startswith(".venv")]
    assert not bad, f"{bad} is in Git"
    for p in HERE.glob("*.md"):
        m = re.search(r"(password|session|token|secret|key)=(?!\[hidden\]|\.\.\.|<)[^\s&;`]{4,}", p.read_text(encoding="utf-8"), re.I)
        assert not m, f"{p.name} shows the value of a {m[1]}"


@check("at least 10 commits in this folder")
def _():
    n = len(commits())
    assert n >= 10, f"you have {n}"


print(f"\n{passed} of {total} checks passed")
print("\nYour program on the clinic's scans:")
for p in ("clinic_permission.json", "monday.xml", "friday.xml"):
    if not (HERE / p).exists():
        print(f"({p} is missing)")
        break
else:
    try:
        r = run("clinic_permission.json", "monday.xml", "friday.xml")
        print((r.stdout + r.stderr).strip() + f"\n(exit code {r.returncode})")
    except Exception as e:  # noqa: BLE001
        print(f"(it did not run: {type(e).__name__})")
print("\nYour commits:")
print("\n".join(commits()[:40]) or "(none)")
sys.exit(passed != total)

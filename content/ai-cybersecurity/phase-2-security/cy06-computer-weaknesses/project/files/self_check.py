"""Checks your audit program on invented computers, and then the rest of your work.

    python3 self_check.py | tee self_check.txt       then commit self_check.txt

It needs a few seconds. It changes nothing, and it does not look at your own computer.
"""
import copy
import hashlib
import json
import random
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
passed = total = 0
audit = None


def say(ok, text, detail=""):
    global passed, total
    total += 1
    passed += bool(ok)
    print(("PASS  " if ok else "FAIL  ") + text + (f" ({detail})" if detail and not ok else ""))


def check(text):
    def run(f):
        try:
            f()
            say(True, text)
        except AssertionError as e:
            say(False, text, str(e))
        except Exception as e:  # noqa: BLE001  the learner's program may break in any way
            say(False, text, f"{type(e).__name__}: {str(e)[:120]}")
    return run


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def words(name):
    return len(re.findall(r"[^\W_][\w'-]*", (HERE / name).read_text(encoding="utf-8")))


# ---------------------------------------------------------------- invented computers
TAKEN = datetime(2027, 3, 9, 21, 0)
DAYS = {"no-password": 0, "second-root": 1, "open-service": 2, "ssh-setting": 3, "old-account": 4, "admin-group": 5, "root-runs": 6, "sudo-rule": 7, "setuid": 8, "open-secret": 9, "service-login": 10, "backup": 11}
RULES = {
    "services": ["22/tcp", "8443/tcp", "123/udp"], "ssh": {"passwordauthentication": "no", "permitrootlogin": "no"},
    "ssh_defaults": {"passwordauthentication": "yes", "permitrootlogin": "prohibit-password"},
    "staff": ["ada", "bola", "dayo"], "admins": ["ada"], "admin_groups": ["sudo", "docker"], "setuid": ["/usr/bin/su"],
    "secrets": ["/etc/shop/key", "/etc/shadow"], "sudo": {"root": ["ALL"], "%sudo": ["ALL"], "bola": ["/usr/bin/systemctl restart shop.service"]},
    "backups": {"orders": 24}, "days": DAYS,
}
GOOD = {"of": "orders", "place": "clinic", "medium": "disk", "connected": True, "made": "2027-03-09T02:00", "sha256": "aa", "restored": {"on": "2027-02-01T09:00", "sha256": "aa"}}


class Computer:
    """A computer on which all is well. Some things look suspicious and are fine."""
    def __init__(self):
        self.rules = copy.deepcopy(RULES)
        self.rules["backups"] = {"orders": 24}
        self.packages = {"shopd": "2.10.0-1", "openssh-server": "1:9.6p1-3ubuntu13.13", "libx": "1.4"}
        self.advisories = [self.advisory("shopd", "2.9.9-7", used=True), self.advisory("openssh-server", "1:9.6p1-3ubuntu13.5", used=True), self.advisory("not-here", "9.0", used=True)]
        self.listening = ["tcp LISTEN 0 128 0.0.0.0:22 0.0.0.0:*", "tcp LISTEN 0 128 [::]:22 [::]:*", "tcp LISTEN 0 9 *:8443 *:*", "udp UNCONN 0 0 0.0.0.0:123 0.0.0.0:*",
                          "tcp LISTEN 0 9 127.0.0.1:3306 0.0.0.0:*", "tcp LISTEN 0 9 [::1]:631 [::]:*", "udp UNCONN 0 0 127.0.0.53%lo:53 0.0.0.0:*"]
        self.sshd = ["# keys only", "passwordAuthentication no", "PasswordAuthentication yes", "Match User dayo", "    X11Forwarding yes", "Match all", "PermitRootLogin no # since 2026"]
        self.passwd = ["root:x:0:0:root:/root:/bin/bash", "sync:x:4:65534:sync:/bin:/bin/sync", "shop:x:990:990::/srv/shop:/usr/sbin/nologin", "nobody:x:65534:65534:nobody:/nonexistent:/bin/sh",
                       "ada:x:1000:1000:Ada,,,:/home/ada:/bin/bash", "bola:x:1001:1001:Bola,,,:/home/bola:/bin/bash", "gone:x:1007:1007::/home/gone:/usr/sbin/nologin"]
        self.group = ["root:x:0:", "sudo:x:27:ada", "docker:x:998:", "shop:x:990:bola"]
        self.status = [f"{line.split(':')[0]} {'P' if ':/home' in line else 'L'} 2026-01-01 0 99999 7 -1" for line in self.passwd]
        self.root_runs = ["/opt/jobs/night.sh", "/usr/sbin/logrotate"]
        self.files = {"/": "755 root root d", "/opt": "755 root root d", "/opt/jobs": "775 root root d", "/opt/jobs/night.sh": "755 root ops f", "/usr": "755 root root d", "/usr/sbin": "755 root root d",
                      "/usr/sbin/logrotate": "755 root root f", "/usr/bin/su": "4755 root root f", "/etc/shop/key": "640 root shop f", "/etc/shadow": "640 root shadow f", "/srv/open": "777 root root d"}
        self.sudoers = ["Defaults env_reset", "root ALL=(ALL:ALL) ALL", "%sudo   ALL=(ALL:ALL) ALL", "bola ALL=(root) NOPASSWD:  /usr/bin/systemctl   restart shop.service"]
        self.copies = [dict(GOOD), {**GOOD, "place": "bank", "medium": "usb", "connected": False, "restored": None}, {**GOOD, "made": "2026-01-01T02:00"}]

    @staticmethod
    def advisory(package, fixed, used=False, cvss=5.0, epss=0.01, published="2027-03-01"):
        return {"id": f"T-{package}-{fixed}", "package": package, "fixed": fixed, "published": published, "cvss": cvss, "epss": epss, "known_exploited": used}

    def text(self):
        parts = [("info", ["name test", "system Test 1", f"taken {TAKEN:%Y-%m-%dT%H:%M}"]), ("packages", [f"{k}\t{v}" for k, v in self.packages.items()]), ("listening", self.listening), ("sshd", self.sshd),
                 ("passwd", self.passwd), ("group", self.group), ("password_status", self.status), ("root_runs", self.root_runs), ("files", [f"{v} {k}" for k, v in self.files.items()]),
                 ("sudoers", self.sudoers), ("backups", json.dumps(self.copies, indent=1).splitlines())]
        return "".join(f"=== {name} ===\n" + "".join(line + "\n" for line in lines) for name, lines in parts)


def due(rule):
    return (TAKEN.date() + timedelta(days=DAYS[rule])).isoformat()


def software(c, r):
    kind, (used, cvss, epss, days) = r.choice(["shopd", "libx"]), r.choice([(True, 4.0, 0.0, 2), (False, 7.0, 0.1, 7), (False, 9.8, 0.01, 30), (False, 6.9, 0.9, 90)])
    day = date(2027, r.randint(1, 3), r.randint(1, 9))
    c.advisories += [c.advisory(kind, {"shopd": "2.10.0-10", "libx": "1.4.1"}[kind], used, cvss, epss, day.isoformat()), c.advisory(kind, {"shopd": "2.10.0-1~rc1", "libx": "1.4~beta"}[kind], True),
                     c.advisory(kind, {"shopd": "2.10.0-9", "libx": "1.4.0.1"}[kind], published=(day + timedelta(days=5)).isoformat())]
    return {("old-software", kind, (day + timedelta(days=days)).isoformat())}


def service(c, r):
    port, kind = r.choice([(r.randint(1000, 8000), r.choice(["tcp", "udp"])), (22, "udp"), (123, "tcp")])
    c.listening += [f"{kind} X 0 5 {a}:{port} *:*" for a in r.sample(["0.0.0.0", "[::]", "*", "192.168.7.5", "[fe80::1%eth0]"], 2)]
    return {("open-service", f"{port}/{kind}")}


def ssh_order(c, r):
    c.sshd.insert(0, "PasswordAuthentication\tyes")
    return {("ssh-setting", "passwordauthentication (everybody)")}


def ssh_missing(c, r):
    c.sshd = [line for line in c.sshd if "PermitRoot" not in line] + ["Match User dayo", "PermitRootLogin no"]              # only for one person
    return {("ssh-setting", "permitrootlogin (everybody)")}


def ssh_exception(c, r):
    c.sshd += ["Match Address 10.0.0.0/8", "PasswordAuthentication yes", "PasswordAuthentication no", "Match all"]
    return {("ssh-setting", "passwordauthentication (Address 10.0.0.0/8)")}


def person(c, r, rule):
    name = r.choice(["old", "temp", "agency"]) + str(r.randint(10, 99))
    uid, gid, shell, state = {"second-root": (0, 0, "/bin/sh", "P"), "service-login": (r.randint(100, 989), 77, "", "L"), "old-account": (r.randint(1010, 2000), 77, r.choice(["/bin/bash", "", "/usr/bin/zsh"]), "L"),
                              "no-password": (991, 991, "/usr/sbin/nologin", "NP"), "admin-group": (992, 998, "/bin/false", "L")}[rule]
    c.passwd.append(f"{name}:x:{uid}:{gid}::/x:{shell}")
    c.status.append(f"{name} {state} 2026-01-01 0 99999 7 -1")
    return {(rule, name)}


def member(c, r):
    c.group[1] = "sudo:x:27:ada,bola"
    return {("admin-group", "bola")}


def recipe(c, r):
    path, rights = r.choice([("/opt/jobs/night.sh", "757 root root f"), ("/opt/jobs", "775 root ops d"), ("/opt/jobs", "1777 root root d"), ("/opt", "755 bola root d"), ("/usr/sbin/logrotate", "775 root ops f"), ("/", "777 root root d")])
    c.files[path] = rights
    return {("root-runs", path)}


def recipe_missing(c, r):
    c.root_runs.append("/srv/new/job.sh")
    return {("root-runs", p) for p in ("/srv", "/srv/new", "/srv/new/job.sh")}


def crown(c, r):
    path = r.choice(["/opt/my tool", "/usr/bin/su2", "/home/ada/x"])
    c.files[path] = r.choice(["4755", "6755", "4700"]) + " root root f"
    return {("setuid", path)}


def secret(c, r):
    if r.random() < 0.5:
        del c.files["/etc/shop/key"]
    else:
        c.files["/etc/shop/key"] = r.choice(["644", "641", "602"]) + " root shop f"
    return {("open-secret", "/etc/shop/key")}


def sudo(c, r):
    who, command = r.choice([("bola", "/usr/bin/systemctl"), ("bola", "ALL"), ("dayo", "/usr/bin/systemctl restart shop.service"), ("%shop", "/opt/*"), ("bola", "!/usr/bin/su")])
    c.sudoers.append(f"{who} ALL=(ALL) {r.choice(['', 'NOPASSWD: ', 'SETENV: NOPASSWD:'])}{command}")
    return {("sudo-rule", f"{who}: {command}")}


def copies(c, r):
    kind = r.randint(1, 6)
    if kind == 1:
        c.copies = c.copies[2:]
        return {("backup", "orders: no good copy")}
    if kind == 2:
        c.copies.pop(1)
        return {("backup", f"orders: {p}") for p in ("fewer than 3", "one kind of medium", "nothing outside", "always connected")}
    if kind == 3:
        for c1 in c.copies:
            c1["restored"] = {"on": "2027-02-01T09:00", "sha256": "ab"}
        return {("backup", "orders: never tested")}
    key, value, problem = {4: ("medium", "disk", "one kind of medium"), 5: ("place", "clinic", "nothing outside"), 6: ("connected", True, "always connected")}[kind]
    c.copies[1][key] = value
    return {("backup", f"orders: {problem}")}


def result(c):
    found = audit(c.text(), copy.deepcopy(c.rules), copy.deepcopy(c.advisories))
    return [(f["rule"], f["thing"], f["due"]) for f in found]


def compare(c, planted):
    expected = {(*p, due(p[0])) if len(p) == 2 else p for p in planted}
    got = result(c)
    lost, invented = sorted(expected - set(got)), sorted(set(got) - expected)
    assert not lost and not invented, "; ".join(filter(None, [f"not found: {lost[0]}" if lost else "", f"found, but it is fine: {invented[0]}" if invented else ""]))
    assert got == sorted(expected, key=lambda f: (f[2], f[0], f[1])), "the order, or something twice"


try:
    from audit import audit
except Exception as e:  # noqa: BLE001
    sys.exit(f"I cannot import audit() from your audit.py: {type(e).__name__}: {e}")


@check("audit.py: a computer on which all is well has no findings")
def _():
    compare(Computer(), set())


PLANTS = {
    "old-software: versions, days and dates": [software], "open-service: doors for others, and doors only for the computer itself": [service],
    "ssh-setting: the first value, the default, and exceptions": [ssh_order, ssh_missing, ssh_exception],
    "second-root, service-login, old-account, no-password": [lambda c, r, k=k: person(c, r, k) for k in ("second-root", "service-login", "old-account", "no-password")],
    "admin-group: members, and the main group": [lambda c, r: person(c, r, "admin-group"), member], "root-runs: the file and all folders above it": [recipe, recipe_missing],
    "setuid: only what was agreed": [crown], "open-secret: readable by others, or missing": [secret], "sudo-rule: exactly this command": [sudo], "backup: good copies and real tests": [copies],
}
for number, (title, plants) in enumerate(PLANTS.items()):
    @check(f"audit.py, {title}")
    def _():
        for seed in range(12):
            r = random.Random(number * 100 + seed)
            for plant in plants:
                c = Computer()
                compare(c, plant(c, r))


@check("audit.py: many problems at once, in the right order")
def _():
    for seed in range(25):
        r, c = random.Random(seed), Computer()
        planted = set()
        for plants in PLANTS.values():
            if r.random() < 0.7:
                planted |= r.choice(plants)(c, r)
        compare(c, planted)


@check("audit.py: without an SSH server, there are no SSH settings to check")
def _():
    c = Computer()
    del c.packages["openssh-server"]
    c.sshd = []
    compare(c, set())


@check("audit.py: a missing or empty part is an error, and not a clean computer")
def _():
    text = Computer().text()
    for part in ("sudoers", "files", "backups", "listening", "info", "packages", "passwd", "password_status"):
        shorter = re.sub(rf"=== {part} ===\n(?:(?!===).*\n)*", "" if part in ("sudoers", "backups", "listening") else f"=== {part} ===\n", text)
        try:
            audit(shorter, copy.deepcopy(RULES), [])
        except Exception:  # noqa: BLE001  any refusal is right
            continue
        raise AssertionError(f"without {part!r}, it still gives an answer")


def command(*arguments, folder=HERE):
    return subprocess.run([sys.executable, str(HERE / "audit.py"), *map(str, arguments)], cwd=folder, capture_output=True, text=True, timeout=60)


@check("The command: a list for people, and the exit codes 0, 1 and 2")
def _():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        c = Computer()
        c.files["/opt/x\x1b[2Jy"] = "4755 root root f"
        (t / "bad.txt").write_text(c.text())
        (t / "good.txt").write_text(Computer().text())
        (t / "half.txt").write_text(Computer().text().split("=== passwd")[0])
        (t / "r.json").write_text(json.dumps(RULES))
        (t / "a.json").write_text("[]")
        (t / "broken.json").write_text("{")
        good, bad = command(t / "good.txt", t / "r.json", t / "a.json"), command(t / "bad.txt", t / "r.json", t / "a.json")
        assert (good.returncode, bad.returncode) == (0, 1), f"exit codes {good.returncode} and {bad.returncode}, not 0 and 1"
        assert "setuid" in bad.stdout and due("setuid") in bad.stdout, "the finding is not in the list"
        assert "\x1b" not in bad.stdout, "a file name can send commands to the terminal"
        for a in ([], [t / "nothing.txt", t / "r.json", t / "a.json"], [t / "half.txt", t / "r.json", t / "a.json"], [t / "good.txt", t / "broken.json", t / "a.json"]):
            r = command(*a)
            assert r.returncode == 2 and "Traceback" not in r.stderr and len(r.stderr.strip()) > 10, "a clear sentence and the code 2 are missing for wrong use"


# ---------------------------------------------------------------- the clinic
def of(name):
    return audit((HERE / name).read_text(encoding="utf-8"), load("rules.json"), load("advisories.json"))


def pairs(findings):
    return {(f["rule"], f["thing"]) for f in findings}


@check("The clinic: audit.py finds everything on hope-server, and nothing else")
def _():
    found = sorted([f["rule"], f["thing"], f["due"]] for f in of("server.txt"))
    assert hashlib.sha256(json.dumps(found).encode()).hexdigest() == "38a3b5b9350f2925871ae75a7d5ae6bf4165090b4271f38a602a149662a5e4e9", f"you have {len(found)} findings. Compare with RULES.md, and look at the parts that you find boring"


def tests(broken=False):
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for f in HERE.iterdir():
            if f.is_file() and f.suffix in (".py", ".txt", ".json"):
                (t / f.name).write_bytes(f.read_bytes())
        if broken:
            with open(t / "audit.py", "a", encoding="utf-8") as f:
                f.write("\n\ndef audit(text, rules, advisories):\n    return []\n")
        out = t / "result.xml"
        subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={out}", "test_audit.py"], cwd=t, capture_output=True, text=True, timeout=300)
        return [all(case.find(k) is None for k in ("failure", "error", "skipped")) for case in ET.parse(out).iter("testcase")]


@check("test_audit.py: at least 10 tests, all green, and at least 6 notice a program that finds nothing")
def _():
    good, bad = tests(), tests(broken=True)
    assert len(good) >= 10 and all(good), f"{len(good)} tests, {good.count(False)} of them red"
    assert bad.count(False) >= 6, f"only {bad.count(False)} notice it"


def real(text, least=3):
    return isinstance(text, str) and len(text.split()) >= least


@check("accepted.json: at most 3 accepted risks, with reason, something instead, a person and an end")
def _():
    accepted = load("accepted.json")
    assert 1 <= len(accepted) <= 3, f"you have {len(accepted)}. One thing on this server may really not be repaired before March"
    known = pairs(of("server.txt"))
    for a in accepted:
        assert (a["rule"], a["thing"]) in known, f"{a['thing']} is not a finding"
        assert a["rule"] not in ("no-password", "second-root", "setuid", "admin-group"), f"{a['rule']} cannot be accepted"
        assert real(a["why"], 6) and real(a["instead"], 6) and a["who"].strip(), f"{a['thing']}: the reason, the protection instead, or the person"
        assert date(2027, 1, 19) <= date.fromisoformat(a["until"]) <= date(2027, 4, 18), f"{a['thing']}: until when? At most 90 days"


@check("plan.json: every finding is closed or accepted, and each step has a test and a way back")
def _():
    findings, plan = of("server.txt"), load("plan.json")
    closed, previous = set(), ""
    when_due = {(f["rule"], f["thing"]): f["due"] for f in findings}
    for number, step in enumerate(plan, 1):
        assert all(real(step[k]) for k in ("do", "test", "back")), f"step {number}: do, test or back"
        datetime.fromisoformat(step["when"])
        assert step["when"] >= previous, f"step {number}: the order of the times"
        previous = step["when"]
        mine = {tuple(c) for c in step["closes"]}
        assert mine <= set(when_due), f"step {number}: {sorted(mine - set(when_due))[:1]} is not a finding"
        assert len(mine) <= 6, f"step {number} closes {len(mine)} findings at once. Which one was it, if something breaks?"
        for f in mine:
            latest = max(when_due[f], "2027-01-20")
            assert step["when"][:10] <= latest, f"step {number}: {f} is due on {when_due[f]}"
        closed |= mine
    accepted = {(a["rule"], a["thing"]) for a in load("accepted.json")}
    left = set(when_due) - closed - accepted
    assert not left, f"nobody takes care of {sorted(left)[:2]}"
    assert len(plan) >= 8, "small steps, please: at least 8"


def parts(name):
    result, current = {}, None
    for line in (HERE / name).read_text(encoding="utf-8").splitlines():
        title = re.fullmatch(r"=== (\w+) ===", line)
        if title:
            current = result.setdefault(title[1], [])
        elif current is not None and line.strip():
            current.append(line)
    return result


@check("repaired.txt: only the accepted findings are left")
def _():
    left = pairs(of("repaired.txt"))
    accepted = {(a["rule"], a["thing"]) for a in load("accepted.json")}
    assert left == accepted, f"still there: {sorted(left - accepted)[:2]}" if left - accepted else f"accepted, but not there any more: {sorted(accepted - left)[:2]}"


@check("repaired.txt: everything that the clinic needs still works")
def _():
    p, old = parts("repaired.txt"), parts("server.txt")
    packages = {line.split("\t")[0] for line in p["packages"]}
    gone = {line.split("\t")[0] for line in old["packages"]} - packages - {"vsftpd", "unzip"}
    assert not gone, f"{sorted(gone)} is needed"
    local = {tuple(line.split()[4].rsplit(":", 1)) for line in p["listening"]}
    assert all(any(q == port and not a.startswith("127.") and a != "[::1]" for a, q in local) for port in ("22", "443", "104")), "a door that is needed is closed"
    assert ("127.0.0.1", "5432") in local, "the database does not answer"
    people = {line.split(":")[0]: line.split(":") for line in p["passwd"]}
    assert all(n in people and people[n][6].endswith("sh") for n in ("sani", "ngozi", "chuka", "amina")), "somebody who works here has no account"
    assert "booking" in people and "postgres" in people, "a program has lost its account"
    groups = {line.split(":")[0]: line.split(":")[3].split(",") for line in p["group"]}
    assert "sani" in groups.get("sudo", []), "nobody is the administrator any more"
    assert "/opt/backup/backup.sh" in p["root_runs"] and "/opt/rayview/bin/rayviewd" in p["root_runs"], "a job of root is gone"
    assert any(line.startswith("chuka") and "/usr/bin/systemctl restart booking.service" in line for line in p["sudoers"]), "chuka cannot restart the booking site"
    secret_file = next((line.split(" ") for line in p["files"] if line.endswith("/etc/booking/secret.env")), None)
    assert secret_file and secret_file[2] == "booking" and int(secret_file[0], 8) & 0o040, "booking cannot read its secret"


@check("own.md: your own computer, at least 150 words. The map of it is not in Git")
def _():
    assert words("own.md") >= 150, f"it has {words('own.md')}"
    tracked = subprocess.run(["git", "ls-files"], cwd=HERE, capture_output=True, text=True).stdout.splitlines()
    bad = [f for f in tracked if re.search(r"(^|/)own.*\.(txt|json)$", f) or f.endswith((".db", ".env"))]
    assert not bad, f"in Git: {bad[:3]}"


@check("restore.txt: a real restore, with two equal hashes and the time that it took")
def _():
    facts = dict(line.split(None, 1) for line in (HERE / "restore.txt").read_text(encoding="utf-8").splitlines() if len(line.split()) >= 2)
    assert re.fullmatch(r"[0-9a-f]{64}", facts["before"].split()[0]) and facts["before"].split()[0] == facts["after"].split()[0], "the two hashes"
    assert timedelta(0) < datetime.fromisoformat(facts["end"].strip()) - datetime.fromisoformat(facts["start"].strip()) < timedelta(hours=12), "start and end"


@check("report.md: 150 to 450 words, and not one technical word")
def _():
    n = words("report.md")
    assert 150 <= n <= 450, f"it has {n} words"
    text = (HERE / "report.md").read_text(encoding="utf-8")
    hard = [w for w in ("root", "sudo", "ssh", "port", "ports", "setuid", "ftp", "cve", "patch", "package", "packages", "privilege", "exploit", "vulnerability", "hash", "snapshot", "docker", "directory", "permission bits", "authentication", "malware", "backdoor", "uid")
            if re.search(rf"\b{re.escape(w)}\b", text, re.I)]
    assert not hard, f"Mrs. Bello does not know: {', '.join(hard)}"


def commits():
    return subprocess.run(["git", "log", "--oneline", "--", "."], cwd=HERE, capture_output=True, text=True).stdout.splitlines()


@check("Git: at least 12 commits")
def _():
    assert len(commits()) >= 12, f"you have {len(commits())}"


print(f"\n{passed} of {total} checks passed\n\nYour commits:")
print("\n".join(commits()[:40]) or "(none)")
sys.exit(passed != total)

#!/usr/bin/env python3
"""Compares a computer with the rules of the house.

    python3 audit.py server.txt rules.json advisories.json

Exit code: 0 nothing found, 1 something found, 2 the check was not possible.
"""
import json
import re
import sys
from datetime import date, datetime, timedelta
from itertools import zip_longest
from pathlib import PurePosixPath

PARTS = ["info", "packages", "listening", "sshd", "passwd", "group", "password_status", "root_runs", "files", "sudoers", "backups"]
NEVER_EMPTY = ["info", "packages", "passwd", "group", "password_status", "files"]
NOBODY = 65534


def read_snapshot(text):
    """The parts of the snapshot. A part that is missing is an error: not checked is not good."""
    parts, current = {}, None
    for line in text.splitlines():
        title = re.fullmatch(r"=== (\w+) ===", line)
        if title:
            current = parts.setdefault(title[1], [])
        elif current is not None:
            current.append(line)
    parts = {name: "\n".join(lines) for name, lines in parts.items()}
    missing = [p for p in PARTS if p not in parts] + [p for p in NEVER_EMPTY if p in parts and not parts[p].strip()]
    if missing:
        raise ValueError(f"The snapshot is not complete. Missing or empty: {', '.join(missing)}")
    return parts


# ---- E02 and E03: old software
def weight(sign):
    return 0 if sign == "" else -1 if sign == "~" else ord(sign) if sign.isalpha() else ord(sign) + 256


def order(x, y):
    return (x > y) - (x < y)


def compare_part(a, b):
    while a or b:
        text_a, digits_a, a = re.match(r"(\D*)(\d*)(.*)", a, re.S).groups()
        text_b, digits_b, b = re.match(r"(\D*)(\d*)(.*)", b, re.S).groups()
        for x, y in zip_longest(text_a, text_b, fillvalue=""):
            if weight(x) != weight(y):
                return order(weight(x), weight(y))
        if int(digits_a or 0) != int(digits_b or 0):
            return order(int(digits_a or 0), int(digits_b or 0))
    return 0


def split_version(version):
    epoch, colon, rest = version.partition(":")
    if not colon:
        epoch, rest = "0", version
    maker, hyphen, revision = rest.rpartition("-")
    return (int(epoch), maker, revision) if hyphen else (int(epoch), rest, "")


def older(a, b):
    (epoch_a, maker_a, revision_a), (epoch_b, maker_b, revision_b) = split_version(a), split_version(b)
    return (order(epoch_a, epoch_b) or compare_part(maker_a, maker_b) or compare_part(revision_a, revision_b)) < 0


def days_for(advisory):
    if advisory["known_exploited"]:
        return 2
    if advisory["cvss"] >= 7:
        return 7 if advisory["epss"] >= 0.1 else 30
    return 90


def old_software(packages, advisories):
    due = {}
    for a in advisories:
        name = a["package"]
        if name in packages and older(packages[name], a["fixed"]):
            day = (date.fromisoformat(a["published"]) + timedelta(days=days_for(a))).isoformat()
            due[name] = min(due.get(name, day), day)
    return due


# ---- lesson 3: open doors
def open_services(text, agreed):
    found = set()
    for line in text.splitlines():
        if line.strip():
            kind, _, _, _, local = line.split()[:5]
            address, port = local.rsplit(":", 1)
            address = address.strip("[]").split("%")[0]
            if not (address.startswith("127.") or address == "::1") and f"{port}/{kind}" not in agreed:
                found.add(f"{port}/{kind}")
    return found


# ---- E04: the door for the administrator
def ssh_settings(text, wanted, defaults):
    settings, exceptions, condition = {}, {}, None
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        keyword, _, value = line.split(" #")[0].replace("\t", " ").strip().partition(" ")
        keyword, value = keyword.lower(), value.strip()
        if keyword == "match":
            condition = None if value.lower() == "all" else value
        elif condition is None:
            settings.setdefault(keyword, value)
        else:
            exceptions.setdefault((condition, keyword), value)
    found = {f"{k} (everybody)" for k in wanted if settings.get(k, defaults.get(k, "")) != wanted[k]}
    return found | {f"{k} ({who})" for (who, k), value in exceptions.items() if k in wanted and value != wanted[k]}


# ---- E05: accounts
def accounts(passwd, group, status, rules):
    found, main_group = set(), {}
    for line in filter(str.strip, passwd.splitlines()):
        name, _, uid, gid, _, _, shell = line.strip().split(":")
        uid, can_log_in = int(uid), not shell.endswith(("/nologin", "/false", "/sync"))
        main_group.setdefault(gid, []).append(name)
        if uid == 0 and name != "root":
            found.add(("second-root", name))
        elif 0 < uid < 1000 and can_log_in:
            found.add(("service-login", name))
        elif uid >= 1000 and uid != NOBODY and can_log_in and name not in rules["staff"]:
            found.add(("old-account", name))
    for line in filter(str.strip, group.splitlines()):
        name, _, gid, members = line.strip().split(":")
        if name in rules["admin_groups"]:
            found |= {("admin-group", p) for p in members.split(",") + main_group.get(gid, []) if p and p != "root" and p not in rules["admins"]}
    found |= {("no-password", line.split()[0]) for line in status.splitlines() if line.split()[1:2] == ["NP"]}
    return found


# ---- E06: files
def files(listing, root_runs, rules):
    known = {}
    for line in filter(str.strip, listing.splitlines()):
        rights, owner, group, kind, path = line.split(" ", 4)
        known[path] = (int(rights, 8), owner, group, kind)

    def others_can_change(path):
        if path not in known:
            return True
        rights, owner, group, _ = known[path]
        return owner != "root" or rights & 0o002 != 0 or (rights & 0o020 != 0 and group != "root")

    places = {str(p) for path in root_runs.splitlines() if path.strip() for p in [PurePosixPath(path), *PurePosixPath(path).parents]}
    found = {("root-runs", p) for p in places if others_can_change(p)}
    found |= {("setuid", p) for p, (rights, _, _, kind) in known.items() if kind == "f" and rights & 0o4000 and p not in rules["setuid"]}
    return found | {("open-secret", p) for p in rules["secrets"] if p not in known or known[p][0] & 0o007}


# ---- E07: sudo
def sudo_rules(text, agreed):
    found = set()
    for line in map(str.strip, text.splitlines()):
        if not line or line.startswith(("#", "Defaults")):
            continue
        who, rest = line.split(None, 1)
        for command in re.sub(r"^\s*\([^)]*\)", "", rest.split("=", 1)[1]).split(","):
            command = " ".join(re.sub(r"^\s*([A-Z_]+:\s*)+", "", command).split())
            if command and command not in agreed.get(who, []):
                found.add(f"{who}: {command}")
    return found


# ---- E08: copies
def backups(copies, needs, now):
    def age(moment):
        return now - datetime.fromisoformat(moment)

    found = set()
    for name, hours in needs.items():
        mine = [c for c in copies if c["of"] == name]
        good = [c for c in mine if timedelta(0) <= age(c["made"]) <= timedelta(hours=hours)]
        if not good:
            found.add(f"{name}: no good copy")
            continue
        tested = any(c["restored"] and timedelta(0) <= age(c["restored"]["on"]) <= timedelta(days=90) and c["restored"]["sha256"] == c["sha256"] for c in mine)
        problems = {"fewer than 3": len(good) < 2, "one kind of medium": len({c["medium"] for c in good}) == 1, "nothing outside": all(c["place"] == "clinic" for c in good),
                    "always connected": all(c["connected"] for c in good), "never tested": not tested}
        found |= {f"{name}: {problem}" for problem, there in problems.items() if there}
    return found


def info(parts):
    facts = dict(line.split(" ", 1) for line in parts["info"].splitlines() if " " in line)
    if "taken" not in facts:
        raise ValueError("The snapshot does not say when it was taken.")
    return facts


def audit(text, rules, advisories):
    """All findings: a list of {"rule", "thing", "due"}, the most urgent first."""
    parts = read_snapshot(text)
    now = datetime.fromisoformat(info(parts)["taken"])
    packages = dict(line.split("\t") for line in parts["packages"].splitlines() if line.strip())
    found = {("open-service", t) for t in open_services(parts["listening"], rules["services"])}
    if "openssh-server" in packages:
        found |= {("ssh-setting", t) for t in ssh_settings(parts["sshd"], rules["ssh"], rules["ssh_defaults"])}
    found |= accounts(parts["passwd"], parts["group"], parts["password_status"], rules)
    found |= files(parts["files"], parts["root_runs"], rules)
    found |= {("sudo-rule", t) for t in sudo_rules(parts["sudoers"], rules["sudo"])}
    found |= {("backup", t) for t in backups(json.loads(parts["backups"] or "[]"), rules["backups"], now)}
    result = [{"rule": r, "thing": t, "due": (now.date() + timedelta(days=rules["days"][r])).isoformat()} for r, t in found]
    result += [{"rule": "old-software", "thing": name, "due": due} for name, due in old_software(packages, advisories).items()]
    return sorted(result, key=lambda f: (f["due"], f["rule"], f["thing"]))


def printable(text):
    return "".join(c if c.isprintable() else "?" for c in text)


def main(arguments):
    if len(arguments) != 3:
        print("Use: python3 audit.py SNAPSHOT RULES ADVISORIES", file=sys.stderr)
        return 2
    try:
        texts = [open(a, encoding="utf-8").read() for a in arguments]
        rules, advisories = json.loads(texts[1]), json.loads(texts[2])
        findings, facts = audit(texts[0], rules, advisories), info(read_snapshot(texts[0]))
    except (OSError, ValueError, KeyError, IndexError, TypeError) as problem:
        print(f"I could not check this computer. {type(problem).__name__}: {problem}", file=sys.stderr)
        return 2
    taken = facts["taken"][:10]
    print(f"AUDIT of {printable(facts.get('name', '?'))}, {facts['taken'].replace('T', ' ')}")
    print(f"{len(findings)} findings, {sum(f['due'] < taken for f in findings)} of them late\n")
    if findings:
        print(f"{'DUE':<16}{'RULE':<15}THING")
    for f in findings:
        print(f"{f['due'] + (' late' if f['due'] < taken else ''):<16}{f['rule']:<15}{printable(f['thing'])}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

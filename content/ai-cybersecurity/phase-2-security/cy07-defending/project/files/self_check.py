"""Checks your detections, your hunt, your timeline, your findings and your write-up.

    python3 self_check.py | tee self_check.txt          then commit self_check.txt
    python3 self_check.py --seed 1234                    the same second night again

It makes two nights in a temporary folder: the night of the incident (seed 7, the same as your lab/) and another night,
with other addresses, names, times and ids. Your rules and your hunt must work on both. It says WHAT is wrong, and not
how to repair it. It connects to nothing, and only runs your hunt.py.
"""
import csv
import json
import random
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from engines import load_sigma, load_suricata, load_yara, sigma_matches, suricata_matches, yara_matches  # noqa: E402
from make_lab import LOGSOURCES, make  # noqa: E402

WORDS = {"web_probe": "the probes against the shop's website", "spray": "the password spraying", "spray_success": "the login that worked",
         "console_no_mfa": "the console login without a second factor", "key_for_other": "the new key for a service account",
         "bucket_public": "the bucket that was opened to everybody", "anon_read": "the anonymous reads of prescriptions",
         "temp_exec": "the program from the Temp folder", "persistence": "the scheduled task that brings it back",
         "beacon": "the regular calls home", "ai_tool": "the chatbot's tool calls after the poisoned review",
         "shadow_delete": "the deleted shadow copies", "note": "the ransom note"}
SIGMA_MUST = ["persistence", "shadow_delete", "bucket_public", "key_for_other", "console_no_mfa", "anon_read", "web_probe", "ai_tool"]
TACTICS = {"Reconnaissance", "Resource Development", "Initial Access", "Execution", "Persistence", "Privilege Escalation",
           "Defense Evasion", "Credential Access", "Discovery", "Lateral Movement", "Collection", "Command and Control",
           "Exfiltration", "Impact"}
TACTICS_MUST = {"Initial Access", "Credential Access", "Persistence", "Command and Control", "Exfiltration", "Impact"}
passed = total = 0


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
        except Exception as e:  # noqa: BLE001  the files may contain anything
            say(False, text, f"{type(e).__name__}: {str(e)[:120]}")
    return run


def read(name):
    p = HERE / name
    assert p.exists(), f"{name} is missing"
    return p.read_text(encoding="utf-8")


def jsonl(folder, name):
    return [json.loads(line) for line in (folder / name).read_text().splitlines() if line.strip()]


def event_id(e):
    return e.get("id") or e.get("eventID") or e.get("RecordID")


seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else random.randint(100, 99999)
tmp = Path(tempfile.mkdtemp())
NIGHTS = {}
for s in (7, seed):
    folder = tmp / f"night-{s}"
    truth = make(s, str(folder))
    bad = {i for ids in truth["behaviours"].values() for i in ids}
    events = {name: jsonl(folder, name) for name in LOGSOURCES}
    NIGHTS[s] = {"folder": folder, "truth": truth, "bad": bad, "events": events,
                 "network": jsonl(folder, "network.jsonl"), "behaviour_of": {i: b for b, ids in truth["behaviours"].items() for i in ids}}
print(f"Two nights: the incident (seed 7) and another one (seed {seed}). To repeat: python3 self_check.py --seed {seed}\n")
DET = HERE / "detections"


def sigma_rules():
    files = sorted(DET.glob("*.yml")) + sorted(DET.glob("*.yaml"))
    return [(f.name, load_sigma(f.read_text(encoding="utf-8"))) for f in files]


def sigma_hits(rule, night):
    hits = set()
    for name, events in night["events"].items():
        hits |= {event_id(e) for e in events if sigma_matches(rule, e, LOGSOURCES[name])}
    return hits


def yara_rules():
    return [(f.name, r) for f in sorted(DET.glob("*.yar")) + sorted(DET.glob("*.yara")) for r in load_yara(f.read_text(encoding="utf-8"))]


def suricata_rules():
    return [(f.name, r) for f in sorted(DET.glob("*.rules")) for r in load_suricata(f.read_text(encoding="utf-8"))]


# ---- Sigma
@check("detections/ has at least 8 Sigma rules, 2 YARA rules and 4 Suricata rules, and every one of them can be read")
def _():
    assert DET.is_dir(), "there is no folder detections/"
    s, y, n = sigma_rules(), yara_rules(), suricata_rules()
    assert len(s) >= 8, f"{len(s)} Sigma rules"
    assert len(y) >= 2, f"{len(y)} YARA rules"
    assert len(n) >= 4, f"{len(n)} Suricata rules"


@check("every Sigma rule says what it is: title, id, description, level, false positives, and an ATT&CK tag")
def _():
    for name, r in sigma_rules():
        missing = [k for k in ("id", "description", "level", "falsepositives", "tags") if not r.get(k)]
        assert not missing, f"{name} has no {missing}"
        assert r["level"] in ("informational", "low", "medium", "high", "critical"), f"{name}: level {r['level']}"
        assert any(str(t).startswith("attack.") for t in r["tags"]), f"{name}: no attack.* tag"
    ids = [str(r["id"]) for _, r in sigma_rules()]
    assert len(ids) == len(set(ids)), "two rules have the same id"


for s in (7, seed):
    @check(f"night {s}: every Sigma rule finds something that happened in the incident, and nothing ordinary")
    def _(s=s):
        night = NIGHTS[s]
        for name, r in sigma_rules():
            hits = sigma_hits(r, night)
            ordinary = hits - night["bad"]
            assert not ordinary, f"{name} also fires on {len(ordinary)} ordinary events"
            assert hits, f"{name} finds nothing"

    @check(f"night {s}: together, your Sigma rules see each step that one log line can show")
    def _(s=s):
        night = NIGHTS[s]
        hits = set().union(*(sigma_hits(r, night) for _, r in sigma_rules()))
        missed = [WORDS[b] for b in SIGMA_MUST if not hits & set(night["truth"]["behaviours"][b])]
        assert not missed, "nothing sees " + "; ".join(missed)
        probes = night["truth"]["behaviours"]["web_probe"]
        assert len(hits & set(probes)) >= 5, f"only {len(hits & set(probes))} of the {len(probes)} probes against the website"


# ---- YARA
for s in (7, seed):
    @check(f"night {s}: your YARA rules recognise both samples of the attack, and none of the ordinary files")
    def _(s=s):
        night = NIGHTS[s]
        data = {p.name: p.read_bytes() for p in (night["folder"] / "samples").iterdir()}
        rules = yara_rules()
        for name, r in rules:
            for good in night["truth"]["good_samples"]:
                assert not yara_matches(r, data[good]), f"{r['name']} in {name} fires on {good}"
            assert any(yara_matches(r, data[b]) for b in night["truth"]["bad_samples"]), f"{r['name']} in {name} recognises no sample"
        for b in night["truth"]["bad_samples"]:
            assert any(yara_matches(r, data[b]) for _, r in rules), f"no rule recognises {b}"


# ---- Suricata
@check("every Suricata rule has its own sid")
def _():
    sids = [r["sid"] for _, r in suricata_rules()]
    assert len(sids) == len(set(sids)), "two rules have the same sid"


for s in (7, seed):
    @check(f"night {s}: no Suricata rule fires on ordinary traffic, and the rules for behaviour still see the website probes")
    def _(s=s):
        night = NIGHTS[s]
        hits = set()
        for name, r in suricata_rules():
            mine = {x["id"] for x in night["network"] if suricata_matches(r, x)}
            assert not mine - night["bad"], f"sid {r['sid']} in {name} fires on {len(mine - night['bad'])} ordinary records"
            hits |= mine
        probes = set(night["truth"]["behaviours"]["web_probe_net"])
        assert len(hits & probes) >= 4, f"only {len(hits & probes)} of the {len(probes)} probes in the network log"


@check("night 7: every Suricata rule fires on the incident, and the calls home are seen")
def _():
    night = NIGHTS[7]
    hits = set()
    for name, r in suricata_rules():
        mine = {x["id"] for x in night["network"] if suricata_matches(r, x)}
        assert mine, f"sid {r['sid']} in {name} finds nothing"
        hits |= mine
    assert hits & set(night["truth"]["behaviours"]["beacon"]), "no rule sees the calls home"


# ---- hunt.py
for s in (7, seed):
    @check(f"night {s}: hunt.py finds the spraying, the account that fell, and the regular calls home, and nothing else")
    def _(s=s):
        night, truth = NIGHTS[s], NIGHTS[s]["truth"]
        r = subprocess.run([sys.executable, str(HERE / "hunt.py"), str(night["folder"])], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, f"hunt.py stopped: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else 'exit code ' + str(r.returncode)}"
        out = json.loads(r.stdout)
        ips = [x["ip"] for x in out["spraying"]]
        assert ips == [truth["attacker"]], f"spraying from {ips}"
        assert out["spraying"][0]["succeeded"] == [truth["victim"]], f"the accounts that fell: {out['spraying'][0]['succeeded']}"
        pairs = [(b["src"], b["sni"]) for b in out["beacons"]]
        assert pairs == [(truth["beacon_src"], truth["beacon_sni"])], f"calls home: {pairs}"
        assert abs(out["beacons"][0]["every_seconds"] - truth["beacon_every"]) <= 3, f"every {out['beacons'][0]['every_seconds']} seconds"


# ---- timeline.csv
@check("timeline.csv: every step of the incident, at its first moment, in UTC, in order")
def _():
    night = NIGHTS[7]
    rows = list(csv.DictReader(read("timeline.csv").splitlines()))
    assert rows, "it is empty"
    assert list(rows[0]) == ["time", "source", "event_id", "what"], f"the columns are {list(rows[0])}"
    times = []
    for row in rows:
        assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", row["time"] or ""), f"{row['time']} is not like 2027-02-12T22:41:07Z"
        times.append(row["time"])
        real = night["truth"]["when"].get(row["event_id"])
        assert real, f"{row['event_id']} is not in the lab"
        assert real == row["time"], f"{row['event_id']} happened at {real}, and not at {row['time']}"
        assert len((row["what"] or "").split()) >= 3, f"say in a few words what happened at {row['time']}"
    assert times == sorted(times), "the rows are not in the order of time"
    have = {night["behaviour_of"].get(r["event_id"]): r["time"] for r in reversed(rows)}
    missing = []
    for b, (_, first) in night["truth"]["first"].items():
        if b == "web_probe_net":
            continue
        got = have.get(b)
        late = got and (datetime.fromisoformat(got[:-1]) - datetime.fromisoformat(first[:-1])).total_seconds() > 1
        if not got or late:
            missing.append(WORDS[b] + (" (not its first moment)" if late else ""))
    assert not missing, "missing: " + "; ".join(missing)


# ---- findings.json
@check("findings.json: at least 8 findings with evidence from the lab, a tactic, the detection that sees it, and a fix")
def _():
    night = NIGHTS[7]
    findings = json.loads(read("findings.json"))
    assert isinstance(findings, list) and len(findings) >= 8, "fewer than 8"
    for f in findings:
        title = f.get("title", "?")
        for k in ("title", "tactic", "evidence", "detected_by", "fix", "confidence"):
            assert f.get(k), f"{title}: no {k}"
        assert f["tactic"] in TACTICS, f"{title}: {f['tactic']} is not an ATT&CK tactic"
        assert f["confidence"] in ("known", "likely", "possible"), f"{title}: confidence is known, likely or possible"
        unknown = [e for e in f["evidence"] if e not in night["truth"]["when"]]
        assert not unknown, f"{title}: {unknown[:3]} are not in the lab"
        assert set(f["evidence"]) & night["bad"], f"{title}: none of its evidence is part of the incident"
        detected = f["detected_by"] if isinstance(f["detected_by"], list) else [f["detected_by"]]
        for d in detected:
            assert (HERE / d).exists() or (DET / d).exists(), f"{title}: {d} does not exist"
        assert len(f["fix"].split()) >= 6, f"{title}: the fix is too short to do"
    missing = TACTICS_MUST - {f["tactic"] for f in findings}
    assert not missing, f"no finding for {sorted(missing)}"


# ---- report.md
@check("report.md: 500 to 1600 words, with a summary, the timeline, how it was detected, the response, what is unknown, and lessons")
def _():
    text = read("report.md")
    n = len(re.findall(r"[^\W_][\w'-]*", text))
    assert 500 <= n <= 1600, f"{n} words"
    heads = " ".join(h.lower() for h in re.findall(r"^#+\s*(.+)$", text, re.M))
    for need, word in (("summary", "summary"), ("timeline", "timeline"), ("detect", "how it was detected"), ("respon", "response"),
                       ("not know", "what we do not know"), ("lesson", "lessons")):
        assert need in heads, f"no heading for {word}"
    truth = NIGHTS[7]["truth"]
    for x in (truth["attacker"], truth["victim"], "kola-prescriptions"):
        assert x in text, f"the report never names {x}"


print(f"\n{passed} of {total} checks pass. {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
sys.exit(0 if passed == total else 1)

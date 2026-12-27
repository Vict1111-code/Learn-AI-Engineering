#!/usr/bin/env python3
"""AI Cybersecurity, module 7 project: the reference must pass self_check.py, and known mistakes must be found.

Usage: python scripts/verify_defending_project.py      (needs PyYAML)
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/ai-cybersecurity/phase-2-security/cy07-defending/project"
SEED = "4242"


def swap(file, old, new):
    def change(t):
        text = (t / file).read_text()
        assert old in text, (file, old[:60])
        (t / file).write_text(text.replace(old, new, 1))
    return change


def add(file, text):
    def change(t):
        (t / file).write_text(text)
    return change


def lagos(t):
    rows = (t / "timeline.csv").read_text().splitlines()
    out = [rows[0]]
    for r in rows[1:]:
        time, rest = r.split(",", 1)
        hour = int(time[11:13]) + 1
        out.append(f"{time[:11]}{hour:02d}{time[13:]},{rest}")
    (t / "timeline.csv").write_text("\n".join(out) + "\n")


def unsorted(t):
    rows = (t / "timeline.csv").read_text().splitlines()
    rows[1], rows[2] = rows[2], rows[1]
    (t / "timeline.csv").write_text("\n".join(rows) + "\n")


D = "detections/"
CASES = {   # name: (the mistake, words that must appear in the failed checks)
    "vssadmin by its name alone": (swap(D + "proc_shadow_copies_deleted.yml", "    CommandLine|contains|all:\n      - 'delete'\n      - 'shadows'\n", ""), "nothing ordinary"),
    "the website bucket is forgotten": (swap(D + "aws_private_bucket_made_public.yml", "selection and not meant_to_be_public", "selection"), "nothing ordinary"),
    "a rule that knows the ids of one night": (add(D + "ids.yml", "title: ids\nid: x-1\ndescription: d\nlevel: high\nfalsepositives: [none]\ntags: [attack.impact]\n"
                                                  "logsource: {product: windows, category: process_creation}\ndetection:\n  selection:\n    RecordID: evt-600a6732\n  condition: selection\n"),
                                               "night 4242: every Sigma rule finds something"),
    "the shadow copy rule is missing": (lambda t: (t / D / "proc_shadow_copies_deleted.yml").unlink(), "deleted shadow copies"),
    "single words of SQL": (swap(D + "web_sql_probe.yml", "      - 'union+select'\n", "      - 'union'\n"), "nothing ordinary"),
    "a modifier that does not exist": (swap(D + "web_path_traversal.yml", "cs-uri-query|contains:", "cs-uri-query|contain:"), "can be read"),
    "a ransom note rule with one string": (swap(D + "kola_lab_ransomware.yar", "filesize < 10KB and 3 of them", "any of them"), "none of the ordinary files"),
    "a loader rule for the name of the note": (lambda t: [swap(D + "kola_lab_ransomware.yar", '"note=READ_ME_TO_RECOVER"', '"READ_ME_TO_RECOVER"')(t),
                                                         swap(D + "kola_lab_ransomware.yar", "$magic and 3 of ($c_*)", "$c_note")(t)], "none of the ordinary files"),
    "a loader rule that needs more than it has": (swap(D + "kola_lab_ransomware.yar", "$magic and 3 of ($c_*)", "$magic and 5 of ($c_*)"), "both samples"),
    "a Suricata rule for a word": (swap(D + "kola_lab_network.rules", 'content:"/.env"; sid:1000004', 'content:"select"; nocase; sid:1000004'), "fires on"),
    "two rules with one sid": (swap(D + "kola_lab_network.rules", "sid:1000005", "sid:1000004"), "its own sid"),
    "the backup is a beacon": (swap("hunt.py", 'and ip_address(r["dst"]) not in OURS', ""), "calls home"),
    "failures counted instead of names": (swap("hunt.py", 'users = {e["user"] for e in fails[start:end + 1]}', 'users = fails[start:end + 1]'), "spraying from"),
    "the address of one night": (swap("hunt.py", "    return sorted(found, key=lambda x: x[\"ip\"])", "    return [x for x in found if x['ip'] == '198.51.100.48']"), "night 4242: hunt.py"),
    "the jitter is ignored": (swap("hunt.py", "MAX_JITTER = 10, 0.1", "MAX_JITTER = 10, 99"), "calls home"),
    "a timeline in Lagos time": (lagos, "happened at"),
    "a timeline out of order": (unsorted, "order of time"),
    "the timeline forgets the ransom note": (swap("timeline.csv", "2027-02-13T03:22:00Z,process.jsonl,evt-d82cba01,The ransom note READ_ME_TO_RECOVER.txt is opened on the desktop of pos-01\n", ""), "ransom note"),
    "no finding for the impact": (swap("findings.json", '"tactic": "Impact"', '"tactic": "Execution"'), "Impact"),
    "evidence that is not in the lab": (swap("findings.json", '"evidence": ["ct-0d25f954"]', '"evidence": ["ct-00000000"]'), "not in the lab"),
    "a report without what we do not know": (swap("report.md", "## What we do not know", "## Open points"), "what we do not know"),
}


def run(change=None):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for f in (P / "files").iterdir():
            shutil.copy(f, t / f.name)
        shutil.copytree(P / "reference", t, dirs_exist_ok=True)
        if change:
            change(t)
        r = subprocess.run([sys.executable, "self_check.py", "--seed", SEED], cwd=t, capture_output=True, text=True, timeout=300)
        return [line for line in r.stdout.splitlines() if line.startswith("FAIL")], r.stdout + r.stderr


bad = 0
fails, out = run()
if fails or "checks pass" not in out:
    bad += 1
    print("BAD reference:\n" + out)
else:
    print("ok  the reference passes")
for name, (change, words) in CASES.items():
    fails, out = run(change)
    ok = any(words in f for f in fails)
    bad += not ok
    print(("ok  " if ok else "BAD ") + name + ("" if ok else f": expected a FAIL with '{words}'\n{out}"))
sys.exit(bool(bad))

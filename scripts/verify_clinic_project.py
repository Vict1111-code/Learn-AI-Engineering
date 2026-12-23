#!/usr/bin/env python3
"""AI Cybersecurity, module 1 project: the reference must pass self_check.sh, and known mistakes must fail the right checks.

Usage: python scripts/verify_clinic_project.py      (needs bash and GNU tools)
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/ai-cybersecurity/phase-1-computers-code-web/cy01-computers-commands-networks/project"
CHECK, FIX = (P / "reference/check.sh").read_text(), (P / "reference/fix.sh").read_text()
CASES = {
    "reference": (CHECK, FIX, set()),
    "numbers typed in by hand": (CHECK.replace('failed=$(grep -c "Failed password" auth.log || true)', "failed=58"), FIX, {"north: Failed logins"}),
    "a list without sort before uniq": (CHECK.replace('"$ADDRESS" | sort | uniq -c', '"$ADDRESS" | uniq -c | sort | cut -c1-6,8- | sed "s/^/      /"'), FIX, None),
    "ports matched by part of the number": (CHECK.replace("grep -vxFf", "grep -vFf"), FIX, {"main: Unexpected open ports"}),
    "local ports counted as open": (CHECK.replace(r"grep '^0\.0\.0\.0:'", "grep ':'"), FIX, {"main: Unexpected open ports", "north: Unexpected open ports"}),
    "only 777 counted as open": (CHECK.replace("-perm /002", "-perm 777"), FIX, {"main: Files others can change", "north: Files others can change"}),
    "tmpwatch mistaken for /tmp": (CHECK.replace("' /tmp/'", "'tmp'"), FIX, {"north: Programs started from /tmp"}),
    "price list still open": (CHECK, FIX.replace("chmod 644 clinic/public/*", "true"), {"after fix.sh: public files can be read by all and changed only by the owner"}),
    "everything locked": (CHECK, FIX + "chmod -R go-rwx clinic\n", {"after fix.sh: public files can be read by all and changed only by the owner"}),
    "a patient file rewritten": (CHECK, FIX.replace("chmod 700", "echo x >> clinic/patients/ada-okon.txt\nchmod 700"), {"fix.sh changed permissions only, never the contents"}),
}


def run(check: str, fix: str) -> tuple[set[str], str]:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for f in (P / "files").iterdir():
            shutil.copy(f, t)
        (t / "check.sh").write_text(check)
        (t / "fix.sh").write_text(fix)
        for f in ("README.md", "report.md", "page-load.md", "network-map.md"):
            (t / f).write_text("x\n")
        r = subprocess.run(["bash", "self_check.sh"], cwd=t, capture_output=True, text=True, timeout=120)
        failed = {ln[6:].split(" is not right")[0] for ln in r.stdout.splitlines() if ln.startswith("FAIL")}
        assert (r.returncode == 0) == (not failed), r.stdout + r.stderr
        return failed, r.stdout + r.stderr


bad = 0
for name, (check, fix, expected) in CASES.items():
    assert name == "reference" or (check, fix) != (CHECK, FIX), name
    failed, out = run(check, fix)
    ok = failed == expected if expected is not None else bool(failed)
    bad += not ok
    print(("ok  " if ok else "BAD ") + f"{name}: failed checks {sorted(failed)}" + ("" if ok else f"\n  expected {expected}\n{out}"))
sys.exit(bool(bad))

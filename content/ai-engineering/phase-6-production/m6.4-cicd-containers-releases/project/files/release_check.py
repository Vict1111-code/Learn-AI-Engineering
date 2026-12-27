"""Check the release setup for Kora Assist: the Dockerfile, the workflow and the canary rules.

Usage: python release_check.py      (standard library only; run it in the folder with Dockerfile, deploy.yml and
canary.py, beside scenarios.py). Every check prints PASS or FAIL. Results go to release_report.json.
"""
import json
import re
import sys
from pathlib import Path

bad = 0
results = []


def check(name, ok, detail=""):
    global bad
    bad += not ok
    results.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def instructions(text):
    """Dockerfile instructions as (KEYWORD, arguments), with line continuations joined and comments dropped."""
    out, buf = [], ""
    for line in text.splitlines():
        s = line.strip()
        if not buf and (not s or s.startswith("#")):
            continue
        buf += " " + s.rstrip("\\").strip() if buf else s.rstrip("\\").strip()
        if not s.endswith("\\"):
            word, _, rest = buf.partition(" ")
            out.append((word.upper(), rest.strip()))
            buf = ""
    return out


SECRET_NAME = re.compile(r"(KEY|SECRET|TOKEN|PASSWORD)", re.I)


def dockerfile_checks(text):
    ins = instructions(text)
    froms = [a for k, a in ins if k == "FROM"]
    image = froms[-1].split()[0] if froms else ""
    pinned = "@sha256:" in image or (":" in image.split("/")[-1] and not image.endswith(":latest"))
    check("the base image is pinned to a version, not latest", pinned, image or "no FROM")
    users = [a for k, a in ins if k == "USER"]
    check("the container runs as a non-root user", bool(users) and users[-1].split(":")[0] not in ("root", "0"),
          users[-1] if users else "no USER")
    pip = next((i for i, (k, a) in enumerate(ins) if k == "RUN" and "pip install" in a), None)
    copy_all = next((i for i, (k, a) in enumerate(ins) if k in ("COPY", "ADD")
                     and (a.split()[0] in (".", "./") or a.split()[0].endswith("/"))), None)
    check("dependencies are installed before the code is copied (layer caching)",
          pip is not None and (copy_all is None or pip < copy_all),
          "no pip install" if pip is None else "the code is copied before pip install")
    leaks = [a.split("=")[0].split()[0] for k, a in ins if k in ("ENV", "ARG") and SECRET_NAME.search(a.split("=")[0])]
    check("no secrets baked into ENV or ARG", not leaks, ", ".join(leaks))
    check("there is a HEALTHCHECK", any(k == "HEALTHCHECK" for k, _ in ins))
    cmd = [a for k, a in ins if k in ("CMD", "ENTRYPOINT")]
    check("the start command uses exec form (a JSON list)", bool(cmd) and cmd[-1].startswith("["),
          cmd[-1] if cmd else "no CMD")


def jobs_of(text):
    jobs, current, inside = {}, None, False
    for line in text.splitlines():
        if re.match(r"^jobs:\s*$", line):
            inside = True
            continue
        if inside and re.match(r"^\S", line):
            inside = False
        if inside:
            m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)
            if m:
                current = m.group(1)
                jobs[current] = ""
            elif current:
                jobs[current] += line + "\n"
    return jobs


def workflow_checks(text):
    top = text.split("\njobs:")[0]
    check("runs on pull requests and on pushes", "pull_request" in top and re.search(r"\bpush\b", top) is not None)
    check("default permissions are read-only",
          re.search(r"^permissions:\s*\n\s+contents:\s*read", top, re.M) is not None and "write" not in top)
    uses = re.findall(r"uses:\s*([^\s#]+)", text)
    unpinned = [u for u in uses if not re.search(r"@[0-9a-f]{40}$", u)]
    check("every action is pinned to a full commit SHA", not unpinned, ", ".join(unpinned))
    jobs = jobs_of(text)
    order = ["test", "eval-gate", "build", "deploy-staging", "deploy-production"]
    missing = [j for j in order if j not in jobs]
    check("the jobs test, eval-gate, build, deploy-staging and deploy-production exist", not missing, ", ".join(missing))
    if missing:
        return
    broken = [f"{b} needs {a}" for a, b in zip(order, order[1:]) if not re.search(rf"needs:\s*\[?\s*{a}\b", jobs[b])]
    check("each job waits for the one before it", not broken, "; ".join(broken))
    check("production deploys through a protected environment",
          re.search(r"environment:\s*production\b", jobs["deploy-production"]) is not None)
    check("images are built and deployed only from pushes, not pull requests",
          "github.event_name == 'push'" in jobs["build"] or "github.ref == 'refs/heads/main'" in jobs["build"])
    oidc_elsewhere = [j for j in jobs if "id-token: write" in jobs[j] and not j.startswith("deploy")]
    check("cloud credentials come from OIDC, only in deploy jobs",
          not oidc_elsewhere and "id-token: write" not in top and not re.search(r"(?i)aws.?secret.?access.?key", text),
          ", ".join(oidc_elsewhere) or "long-lived keys or OIDC at the top level")
    check("no secret is echoed into a command", not re.search(r"echo[^\n]*\$\{\{\s*secrets\.", text))
    check("the test and eval-gate jobs have a timeout",
          all("timeout-minutes" in jobs[j] for j in ("test", "eval-gate")))


def canary_checks():
    sys.path.insert(0, ".")
    from canary import decide
    from scenarios import SCENARIOS
    for name, sc in SCENARIOS.items():
        got = [decide(dict(b), dict(c)) for b, c in sc["checkpoints"]]
        check(f"canary: {name}", got == sc["expect"], f"expected {sc['expect']}, got {got}")


for path, fn in (("Dockerfile", dockerfile_checks), ("deploy.yml", workflow_checks)):
    if Path(path).exists():
        fn(Path(path).read_text())
    else:
        check(f"{path} exists", False, "not found")
if Path("canary.py").exists():
    canary_checks()
else:
    check("canary.py exists", False, "not found")

json.dump(results, open("release_report.json", "w"), indent=2)
print(f"\n{bad} problem(s)" if bad else "\nAll checks pass.")
sys.exit(1 if bad else 0)

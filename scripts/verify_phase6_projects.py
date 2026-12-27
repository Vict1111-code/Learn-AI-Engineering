#!/usr/bin/env python3
"""AI Engineering, phase 6: each project's checker must accept the reference solution and catch a known mistake.

Usage: python scripts/verify_phase6_projects.py [content_dir]     (standard library only; no network or API key)
Modules that are not in the repository yet are skipped.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "content") / "ai-engineering/phase-6-production"
bad = 0


def sh(args, cwd):
    return subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True, timeout=900)


def workspace(project):
    t = Path(tempfile.mkdtemp())
    for sub in ("files", "reference"):
        for f in (project / sub).rglob("*"):
            if f.is_file():
                dest = t / f.relative_to(project / sub)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, dest)
    return t


def failed(proc):
    """The names of the failed checks, from the checker's FAIL lines."""
    return {line[6:].strip() for line in proc.stdout.splitlines() if line.startswith("FAIL  ")}


def expect(name, got, must_fail):
    global bad
    ok = not got if must_fail is None else any(g.startswith(m) for g in got for m in must_fail)
    print(("ok   " if ok else "BAD  ") + name + (f"  failed: {sorted(got)}" if got else ""))
    bad += not ok


def m61(project):
    t = workspace(project)
    expect("m6.1 reference API", failed(sh(["api_check.py"], t)), None)
    src = (t / "app.py").read_text()
    weak = src.replace('"SELECT id, title, body, embedding FROM documents WHERE tenant_id = ?", (tenant,)',
                       '"SELECT id, title, body, embedding FROM documents", ()')
    assert weak != src, "m6.1 mutation did not apply"
    (t / "app.py").write_text(weak)
    expect("m6.1 retrieval without a tenant filter is caught", failed(sh(["api_check.py"], t)),
           {"search never returns another tenant's documents", "answers never cite another tenant's documents"})


def m62(project):
    t = workspace(project)
    expect("m6.2 reference configuration", failed(sh(["cost_check.py"], t)), None)
    config = json.loads((t / "config.json").read_text())
    for rc in config["routes"].values():
        rc["model"] = "small"
    (t / "config.json").write_text(json.dumps(config))
    expect("m6.2 small model everywhere is caught", failed(sh(["cost_check.py"], t)),
           {"refund quality drops", "complaint quality drops"})


def m63(project):
    t = workspace(project)
    expect("m6.3 reference plan", failed(sh(["serving_check.py"], t)), None)
    plan = json.loads((t / "plan.json").read_text())
    plan["replicas"] = 1
    (t / "plan.json").write_text(json.dumps(plan))
    expect("m6.3 too few replicas is caught", failed(sh(["serving_check.py"], t)), {"capacity covers the peak"})


def m64(project):
    t = workspace(project)
    expect("m6.4 reference release setup", failed(sh(["release_check.py"], t)), None)
    src = (t / "canary.py").read_text()
    weak = src.replace('''    if canary["eval_score"] is not None and baseline["eval_score"] is not None \\
            and canary["eval_score"] < baseline["eval_score"] - MAX_EVAL_DROP:
        return "rollback"
''', "")
    assert weak != src, "m6.4 mutation did not apply"
    (t / "canary.py").write_text(weak)
    expect("m6.4 canary that ignores the grader is caught", failed(sh(["release_check.py"], t)),
           {"canary: worse answers, the grader notices"})

def m65(project):
    t = workspace(project)
    expect("m6.5 reference pipeline", failed(sh(["mlops_check.py"], t)), None)
    src = (t / "pipeline.py").read_text()
    blind = src.replace("OOV_ALARM = 0.02", "OOV_ALARM = 0.5").replace("ACCURACY_FLOOR = 0.75", "ACCURACY_FLOOR = 0.0")
    assert blind.count("= 0.5") > src.count("= 0.5") and "ACCURACY_FLOOR = 0.0" in blind, "m6.5 mutation did not apply"
    (t / "pipeline.py").write_text(blind)
    expect("m6.5 pipeline whose alarms never fire is caught", failed(sh(["mlops_check.py"], t)),
           {"the launch is flagged as drift", "a retrained model is promoted"})

def m66(project):
    t = workspace(project)
    expect("m6.6 reference policy and alerts", failed(sh(["reliability_check.py"], t)), None)
    src = (t / "resilience.py").read_text()
    no_breaker = src.replace("OPEN_AFTER = 5 ", "OPEN_AFTER = 10**9 ")
    assert no_breaker != src, "m6.6 mutation did not apply"
    (t / "resilience.py").write_text(no_breaker)
    expect("m6.6 policy without a working breaker is caught", failed(sh(["reliability_check.py"], t)),
           {"the sick primary is left alone"})

def p6(project):
    t = workspace(project)
    expect("p6 reference service and deploy files", failed(sh(["launch_check.py"], t)), None)
    src = (t / "service.py").read_text()
    leaky = src.replace("self.world.store.search(clean, k=3, tenant=tenant)", "self.world.store.search(clean, k=3)")
    assert leaky != src, "p6 mutation did not apply"
    (t / "service.py").write_text(leaky)
    expect("p6 search without a tenant filter is caught", failed(sh(["launch_check.py"], t)),
           {"answers only ever cite the caller's own articles"})


CHECKS = {"m6.1-service-architecture-data-stores": m61, "m6.2-cost-latency-control": m62,
          "m6.3-serving-open-weight-models": m63, "m6.4-cicd-containers-releases": m64,
          "m6.5-mlops": m65, "m6.6-reliability": m66, "p6-deployed-ai-service": p6}

for name, fn in CHECKS.items():
    project = ROOT / name / "project"
    if project.exists():
        fn(project)
    else:
        print(f"skip {name} (not in the repository yet)")
print(f"{bad} problem(s)")
sys.exit(1 if bad else 0)

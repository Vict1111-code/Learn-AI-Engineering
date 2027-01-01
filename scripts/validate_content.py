#!/usr/bin/env python3
"""Structural checks for all content. Exit code 1 if anything is wrong."""
import json, re, sys
from pathlib import Path
import yaml

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "content"
errors: list[str] = []
def err(m): errors.append(m)

index = ROOT / "courses.json"
courses = json.loads(index.read_text())["courses"] if index.exists() else [{"id": "course", "file": "curriculum.json"}]
if index.exists():                                   # e.g. work started before a course had its own folder
    for p in [*ROOT.glob("phase-*"), *ROOT.glob("curriculum.json")]:
        err(f"content/{p.name}: belongs in its course's folder, such as content/ai-engineering/")
url_re = re.compile(r"^https://")
ready = 0
ids: list[str] = []
for course in courses:
    base = (ROOT / course["file"]).parent
    cur = json.loads((ROOT / course["file"]).read_text())
    ids += [u["id"] for ph in cur["phases"] for u in ph["modules"]]
    if len(ids) != len(set(ids)): err(f"{course['id']}: a module id is used twice (ids are shared by all courses)")
    if cur.get("pass_mark") != 80: err("pass_mark must be 80")
    for c in cur.get("certifications", []):
        missing = [k for k in ("title", "provider", "url", "why", "checked") if not c.get(k)]
        if missing: err(f"certification {c.get('title')!r} lacks {missing}")
        if not str(c.get("url", "")).startswith("https://"): err(f"certification {c.get('title')!r}: url must be https")
    for ph in cur["phases"]:
        if sum(u["hours"] for u in ph["modules"]) != ph["hours"]:
            err(f"{ph['id']}: module hours {sum(u['hours'] for u in ph['modules'])} != phase hours {ph['hours']}")
    for ph in cur["phases"]:
        for u in ph["modules"]:
            if u.get("status") != "ready":
                continue
            ready += 1
            d = base / ph["dir"] / u["dir"]
            if not (d / "module.yaml").exists(): err(f"{u['id']}: module.yaml missing"); continue
            meta = yaml.safe_load((d / "module.yaml").read_text())
            for k in ("objectives", "prerequisites"):
                for x in meta.get(k) or []:
                    if not isinstance(x, str): err(f"{u['id']}: {k} item is not text (quote it, it contains a colon): {x}")
            for k in ("videos", "resources", "github_examples", "related_practice"):
                for r in meta.get(k) or []:
                    for f, v in r.items():
                        if isinstance(v, dict) or (isinstance(v, list) and f != "use_with"): err(f"{u['id']}: {k} {f} is not text: {v}")
            for k in ("id", "title", "hours", "summary", "objectives", "videos", "resources", "project"):
                if k not in meta: err(f"{u['id']}: module.yaml missing {k}")
            if meta.get("id") != u["id"]: err(f"{u['id']}: id mismatch in module.yaml")
            if meta.get("hours") != u["hours"]: err(f"{u['id']}: hours mismatch")
            for v in meta.get("videos", []):
                if not (v.get("youtube_id") or v.get("url")): err(f"{u['id']}: video without id or url: {v.get('title')}")
                if v.get("youtube_id") and not re.fullmatch(r"[A-Za-z0-9_-]{11}", v["youtube_id"]): err(f"{u['id']}: bad youtube id {v['youtube_id']}")
                if v.get("url") and not url_re.match(v["url"]): err(f"{u['id']}: video url must be https")
            for k in ("resources", "github_examples", "related_practice"):
                for r in meta.get(k, []):
                    if not url_re.match(r.get("url", "")): err(f"{u['id']}: {k} url must be https: {r.get('title')}")
            concepts = sorted((d / "concepts").glob("*.md"))
            is_project = u["kind"] == "project"      # a phase project has guides instead of lessons, and no drills
            need = 1 if is_project else 3
            if len(concepts) < need: err(f"{u['id']}: needs at least {need} concepts")
            for c in concepts:
                t = c.read_text()
                if not t.startswith("---\n"): err(f"{c}: missing frontmatter"); continue
                try:
                    fm = yaml.safe_load(t[4:].split("\n---", 1)[0]) or {}
                    if not fm.get("title"): err(f"{c.name}: frontmatter has no title")
                except yaml.YAMLError as e:
                    err(f"{c.name}: frontmatter is not valid YAML (quote titles that contain a colon): {e.problem}")
                for h in ("## Concept", "## Deep dive", "## Real-life scenario", "## Check yourself"):
                    if h not in t: err(f"{c.name}: missing section {h}")
                if "What if" not in t and "what if" not in t: err(f"{c.name}: no 'what if' consequence framing")
                if len(t.split()) < 450: err(f"{c.name}: only {len(t.split())} words, too thin")
            cids = {(yaml.safe_load(c.read_text()[4:].split("\n---", 1)[0]) or {}).get("id") for c in concepts if c.read_text().startswith("---\n")}
            for k in ("videos", "resources", "github_examples"):
                for r in meta.get(k) or []:
                    for x in set(r.get("use_with") or []) - cids: err(f"{u['id']}: {k} use_with names an unknown lesson {x}: {r.get('title')}")
            if meta.get("plan"):
                eids = {p.name for p in (d / "exercises").iterdir() if p.is_dir()} if (d / "exercises").is_dir() else set()
                for key, known in (("concepts", cids), ("exercises", eids)):
                    planned = [x for day in meta["plan"] for x in day.get(key) or []]
                    if sorted(planned) != sorted(known): err(f"{u['id']}: the daily plan must list every one of the {key} once; difference: {sorted(set(planned) ^ known) or 'repeated items'}")
                if [day["day"] for day in meta["plan"]] != list(range(1, len(meta["plan"]) + 1)): err(f"{u['id']}: plan days must be 1, 2, 3...")
                if not any(day.get("project") for day in meta["plan"]): err(f"{u['id']}: the plan never reaches the project")
            if not (d / "examples.md").exists(): err(f"{u['id']}: examples.md missing")
            exs = [p for p in (d / "exercises").iterdir() if p.is_dir()] if (d / "exercises").is_dir() else []
            if len(exs) < 3 and not is_project: err(f"{u['id']}: needs at least 3 exercises")
            for e in exs:
                shell = (e / "checks.yaml").exists()      # a terminal exercise; scripts/verify_shell.py runs it
                for f in ("README.md", "starter.sh", "reference.sh") if shell else ("README.md", "starter.py", "reference.py", "test_solution.py"):
                    if not (e / f).exists(): err(f"{e}: missing {f}")
                if shell and len(yaml.safe_load((e / "checks.yaml").read_text())["cases"]) < 1: err(f"{e}: no cases")
            for f in sorted((d / "project" / "files").glob("*.py")):
                compile(f.read_text(), str(f), "exec")
            rub = d / "project" / "rubric.yaml"
            for x in ((yaml.safe_load(rub.read_text()) or {}).get("red_flags") or []) if rub.exists() else []:
                if not isinstance(x, str): err(f"{u['id']}: red flag is not text (quote it): {x}")
            if not (d / "project" / "brief.md").exists() or not rub.exists(): err(f"{u['id']}: project brief/rubric missing")
            else:
                r = yaml.safe_load(rub.read_text())
                tot = sum(c["points"] for c in r["criteria"])
                if tot != 100: err(f"{u['id']}: rubric points sum to {tot}, not 100")
                if r.get("pass_mark") != 80: err(f"{u['id']}: rubric pass_mark must be 80")
                ids_ = [c["id"] for c in r["criteria"]]
                if len(ids_) != len(set(ids_)): err(f"{u['id']}: duplicate criterion ids")

print(f"{ready} ready modules checked, {len(errors)} problems")
for e in errors: print(" -", e)
sys.exit(1 if errors else 0)

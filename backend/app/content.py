"""Loads curriculum content from the content/ directory (read-only)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

_FM = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.S)


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def split_frontmatter(text: str) -> tuple[dict, str]:
    m = _FM.match(text)
    if not m:
        return {}, text
    return (yaml.safe_load(m.group(1)) or {}), m.group(2).lstrip("\n")


class ContentStore:
    """Every course under content/. `courses.json` lists them; without it there is one course, `curriculum.json`.
    Module ids are unique across courses, so a learner's progress rows need no course column."""

    def __init__(self, root: Path):
        self.root = Path(root)
        index = self.root / "courses.json"
        entries = (json.loads(_read(index))["courses"] if index.exists()
                   else [{"id": "ai-engineering", "title": "AI Engineering", "file": "curriculum.json"}])
        self._courses: dict[str, dict] = {}
        for e in entries:
            f = self.root / e["file"]
            self._courses[e["id"]] = {**e, "dir": f.parent, "cur": json.loads(_read(f))}
        self.default_course = entries[0]["id"]
        self._units = {cid: [{**u, "phase_id": ph["id"], "phase_dir": ph.get("dir"), "course_id": cid}
                             for ph in c["cur"]["phases"] for u in ph["modules"]] for cid, c in self._courses.items()}
        self._by_id = {u["id"]: u for units in self._units.values() for u in units}

    # ---- curriculum ----------------------------------------------------
    def courses(self) -> list[dict]:
        return [{"id": cid, "title": c["title"], "summary": c.get("summary", "")} for cid, c in self._courses.items()]

    def has_course(self, course_id: str) -> bool:
        return course_id in self._courses

    def course_of(self, module_id: str) -> str | None:
        return (self._by_id.get(module_id) or {}).get("course_id")

    def pass_mark(self, course_id: str | None = None) -> int:
        return int(self._courses[course_id or self.default_course]["cur"].get("pass_mark", 80))

    def certifications(self, course_id: str | None = None) -> list[dict]:
        """Outside certifications that fit the course, each checked by hand on its provider's own page (see `checked`)."""
        return self._courses[course_id or self.default_course]["cur"].get("certifications", [])

    def phases(self, course_id: str | None = None) -> list[dict]:
        return self._courses[course_id or self.default_course]["cur"]["phases"]

    def units(self, course_id: str | None = None) -> list[dict]:
        """Flat, ordered list of every module/project in one course, with its phase info."""
        return self._units[course_id or self.default_course]

    def unit(self, module_id: str) -> dict | None:
        return self._by_id.get(module_id)

    def module_dir(self, module_id: str) -> Path | None:
        u = self.unit(module_id)
        if not u or not u.get("dir") or not u.get("phase_dir"):
            return None
        d = self._courses[u["course_id"]]["dir"] / u["phase_dir"] / u["dir"]
        return d if d.is_dir() and (d / "module.yaml").exists() else None

    def has_content(self, module_id: str) -> bool:
        return self.module_dir(module_id) is not None

    # ---- module --------------------------------------------------------
    def load_module(self, module_id: str) -> dict | None:
        d = self.module_dir(module_id)
        if d is None:
            return None
        meta = yaml.safe_load(_read(d / "module.yaml")) or {}
        concepts = []
        for p in sorted((d / "concepts").glob("*.md")) if (d / "concepts").is_dir() else []:
            fm, body = split_frontmatter(_read(p))
            concepts.append({"id": fm.get("id", p.stem), "title": fm.get("title", p.stem),
                             "minutes": fm.get("minutes"), "markdown": body})
        examples = _read(d / "examples.md") if (d / "examples.md").exists() else ""
        project = None
        grader_notes = ""                                # the auditor's answer key; the API never sends it to learners
        if (d / "project" / "brief.md").exists():
            rub = yaml.safe_load(_read(d / "project" / "rubric.yaml")) if (d / "project" / "rubric.yaml").exists() else {}
            grader_notes = (rub or {}).pop("grader_notes", "")
            project = {**{k: meta.get("project", {}).get(k) for k in ("title", "hours_budget")},
                       "brief_markdown": _read(d / "project" / "brief.md"), "rubric": rub,
                       "files": [{"name": p.name, "content": _read(p)} for p in sorted((d / "project" / "files").glob("*"))
                                 if p.is_file()]}
        return {
            "id": module_id,
            "kind": (self.unit(module_id) or {}).get("kind", "module"),
            "title": meta.get("title"),
            "hours": meta.get("hours"),
            "summary": (meta.get("summary") or "").strip(),
            "objectives": meta.get("objectives", []),
            "prerequisites": meta.get("prerequisites", []),
            "course_id": self.course_of(module_id),
            "plan": meta.get("plan", []),
            "scratchpad": meta.get("scratchpad"),            # "python": a place to run lesson examples, under each lesson
            "videos": meta.get("videos", []),
            "resources": meta.get("resources", []),
            "github_examples": meta.get("github_examples", []),
            "related_practice": meta.get("related_practice", []),
            "concepts": concepts,
            "examples_markdown": examples,
            "exercises": self.list_exercises(module_id),
            "project": project,
            "grader_notes": grader_notes,
        }

    # ---- exercises -----------------------------------------------------
    def _ex_dir(self, module_id: str, ex_id: str) -> Path | None:
        d = self.module_dir(module_id)
        if d is None or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", ex_id):
            return None
        p = d / "exercises" / ex_id
        return p if p.is_dir() else None

    def list_exercises(self, module_id: str) -> list[dict]:
        d = self.module_dir(module_id)
        if d is None or not (d / "exercises").is_dir():
            return []
        out = []
        for p in sorted((d / "exercises").iterdir()):
            if not p.is_dir():
                continue
            shell = (p / "checks.yaml").exists()
            ext = "sh" if shell else "py"
            tests = _read(p / "test_solution.py") if (p / "test_solution.py").exists() else ""
            out.append({
                "id": p.name,
                "title": _read(p / "README.md").splitlines()[0].lstrip("# ").strip() if (p / "README.md").exists() else p.name,
                "readme_markdown": _read(p / "README.md") if (p / "README.md").exists() else "",
                "starter_code": _read(p / f"starter.{ext}") if (p / f"starter.{ext}").exists() else "",
                "test_code": tests,
                "kind": "shell" if shell else "python",
                # Shell exercises carry their practice files and checks; the browser terminal runs both.
                "shell": yaml.safe_load(_read(p / "checks.yaml")) if shell else None,
                # PyTorch is not available in the browser playground, so these run on the learner's computer.
                "runtime": "local" if re.search(r"^(?:import|from) torch\b", tests, re.M) else "browser",
            })
        return out

    def exercise_ids(self, module_id: str) -> list[str]:
        return [e["id"] for e in self.list_exercises(module_id)]

    def reference_solution(self, module_id: str, ex_id: str) -> str | None:
        p = self._ex_dir(module_id, ex_id)
        if p is None:
            return None
        f = next((p / n for n in ("reference.py", "reference.sh") if (p / n).exists()), None)
        return _read(f) if f else None

    def solution_filename(self, module_id: str, ex_id: str) -> str:
        p = self._ex_dir(module_id, ex_id)
        return "solution.sh" if p is not None and (p / "checks.yaml").exists() else "solution.py"

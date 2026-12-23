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
    def __init__(self, root: Path):
        self.root = Path(root)
        self._cur = json.loads(_read(self.root / "curriculum.json"))

    # ---- curriculum ----------------------------------------------------
    @property
    def pass_mark(self) -> int:
        return int(self._cur.get("pass_mark", 80))

    def phases(self) -> list[dict]:
        return self._cur["phases"]

    def units(self) -> list[dict]:
        """Flat, ordered list of every module/project with its phase info."""
        out = []
        for ph in self.phases():
            for u in ph["modules"]:
                out.append({**u, "phase_id": ph["id"], "phase_dir": ph.get("dir")})
        return out

    def unit(self, module_id: str) -> dict | None:
        return next((u for u in self.units() if u["id"] == module_id), None)

    def module_dir(self, module_id: str) -> Path | None:
        u = self.unit(module_id)
        if not u or not u.get("dir") or not u.get("phase_dir"):
            return None
        d = self.root / u["phase_dir"] / u["dir"]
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
        if (d / "project" / "brief.md").exists():
            rub = yaml.safe_load(_read(d / "project" / "rubric.yaml")) if (d / "project" / "rubric.yaml").exists() else {}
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
            "videos": meta.get("videos", []),
            "resources": meta.get("resources", []),
            "github_examples": meta.get("github_examples", []),
            "related_practice": meta.get("related_practice", []),
            "concepts": concepts,
            "examples_markdown": examples,
            "exercises": self.list_exercises(module_id),
            "project": project,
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
            tests = _read(p / "test_solution.py") if (p / "test_solution.py").exists() else ""
            out.append({
                "id": p.name,
                "title": _read(p / "README.md").splitlines()[0].lstrip("# ").strip() if (p / "README.md").exists() else p.name,
                "readme_markdown": _read(p / "README.md") if (p / "README.md").exists() else "",
                "starter_code": _read(p / "starter.py") if (p / "starter.py").exists() else "",
                "test_code": tests,
                "kind": "python",
                # PyTorch is not available in the browser playground, so these run on the learner's computer.
                "runtime": "local" if re.search(r"^(?:import|from) torch\b", tests, re.M) else "browser",
            })
        return out

    def exercise_ids(self, module_id: str) -> list[str]:
        return [e["id"] for e in self.list_exercises(module_id)]

    def reference_solution(self, module_id: str, ex_id: str) -> str | None:
        p = self._ex_dir(module_id, ex_id)
        if p is None or not (p / "reference.py").exists():
            return None
        return _read(p / "reference.py")

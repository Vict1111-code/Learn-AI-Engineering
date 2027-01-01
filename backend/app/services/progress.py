"""Progress, gating and dashboard metrics. Pure functions over a DB session."""
from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from ..content import ContentStore
from ..models import ConceptRead, ExerciseAttempt, ProjectSubmission, StudyLog


def best_submission(db: Session, user_id: str, module_id: str) -> ProjectSubmission | None:
    return db.scalars(
        select(ProjectSubmission).where(ProjectSubmission.user_id == user_id, ProjectSubmission.module_id == module_id)
        .order_by(ProjectSubmission.score.desc(), ProjectSubmission.id.desc())
    ).first()


def module_passed(db: Session, user_id: str, module_id: str) -> bool:
    return db.scalar(select(func.count()).select_from(ProjectSubmission)
                     .where(ProjectSubmission.user_id == user_id, ProjectSubmission.module_id == module_id, ProjectSubmission.passed.is_(True))) > 0


def passed_exercises(db: Session, user_id: str, module_id: str) -> set[str]:
    return set(db.scalars(select(ExerciseAttempt.exercise_id)
                          .where(ExerciseAttempt.user_id == user_id, ExerciseAttempt.module_id == module_id, ExerciseAttempt.passed.is_(True))))


def failed_attempts(db: Session, user_id: str, module_id: str, exercise_id: str) -> int:
    return db.scalar(select(func.count()).select_from(ExerciseAttempt).where(
        ExerciseAttempt.user_id == user_id, ExerciseAttempt.module_id == module_id, ExerciseAttempt.exercise_id == exercise_id,
        ExerciseAttempt.passed.is_(False))) or 0


def is_unlocked(db: Session, user_id: str, content: ContentStore, module_id: str) -> bool:
    """A unit unlocks only when the previous unit in the same course has a passed project (score >= pass mark)."""
    course = content.course_of(module_id)
    if course is None:
        return False
    units = content.units(course)
    for i, u in enumerate(units):
        if u["id"] == module_id:
            return i == 0 or module_passed(db, user_id, units[i - 1]["id"])
    return False


class Snapshot:
    """All progress needed for whole-course views, read in a fixed number of queries.
    Asking per module costs hundreds of round trips, which is seconds when the database is remote."""

    def __init__(self, db: Session, user_id: str, content: ContentStore, course_id: str | None = None):
        self.content = content
        self.units = content.units(course_id)
        self.best: dict[str, float] = {}
        self.submissions: dict[str, int] = {}
        self.passed: set[str] = set()
        for mid, best, n, n_passed in db.execute(select(
                ProjectSubmission.module_id, func.max(ProjectSubmission.score), func.count(),
                func.sum(case((ProjectSubmission.passed.is_(True), 1), else_=0)))
                .where(ProjectSubmission.user_id == user_id).group_by(ProjectSubmission.module_id)):
            self.best[mid], self.submissions[mid] = best, n
            if n_passed:
                self.passed.add(mid)
        self.exercises: dict[str, set[str]] = {}
        for mid, ex in db.execute(select(ExerciseAttempt.module_id, ExerciseAttempt.exercise_id)
                                  .where(ExerciseAttempt.user_id == user_id, ExerciseAttempt.passed.is_(True)).distinct()):
            self.exercises.setdefault(mid, set()).add(ex)
        self.concepts: dict[str, set[str]] = {}
        for mid, cid in db.execute(select(ConceptRead.module_id, ConceptRead.concept_id).where(ConceptRead.user_id == user_id)):
            self.concepts.setdefault(mid, set()).add(cid)
        ids = [u["id"] for u in self.units]
        self.unlocked = {m for i, m in enumerate(ids) if i == 0 or ids[i - 1] in self.passed}

    def status(self, module_id: str) -> str:
        if module_id in self.passed:
            return "passed"
        if module_id not in self.unlocked:
            return "locked"
        if not self.content.has_content(module_id):
            return "coming_soon"
        touched = module_id in self.exercises or module_id in self.concepts or module_id in self.submissions
        return "in_progress" if touched else "available"

    def xp(self) -> int:
        return int(round(sum(u["hours"] * 10 * (1.25 if self.submissions[u["id"]] == 1 else 1.0)
                             for u in self.units if u["id"] in self.passed)))


def plan_view(plan: list[dict], concepts: set[str], exercises: set[str], passed: bool) -> list[dict]:
    """The module's day-by-day plan with each item marked done or not, from progress that is already recorded."""
    out = []
    for d in plan or []:
        items = ([{"kind": "concept", "id": c, "done": c in concepts} for c in d.get("concepts") or []]
                 + [{"kind": "exercise", "id": e, "done": e in exercises} for e in d.get("exercises") or []]
                 + ([{"kind": "project", "id": "project", "done": passed}] if d.get("project") else []))
        # A day with nothing to tick is a day of project work, so it is done when the project has passed.
        out.append({"day": d["day"], "title": d["title"], "focus": d.get("focus", ""), "items": items,
                    "done": all(i["done"] for i in items) if items else passed})
    return out


def curriculum_view(db: Session, user_id: str, content: ContentStore, course_id: str | None = None) -> dict:
    snap = Snapshot(db, user_id, content, course_id)
    phases = []
    for ph in content.phases(course_id):
        mods = []
        for u in ph["modules"]:
            ex_ids = content.exercise_ids(u["id"])
            done = snap.exercises.get(u["id"], set())
            mods.append({
                "id": u["id"], "title": u["title"], "hours": u["hours"], "kind": u["kind"],
                "status": snap.status(u["id"]),
                "has_content": content.has_content(u["id"]),
                "exercises_total": len(ex_ids), "exercises_passed": len([e for e in ex_ids if e in done]),
                "best_score": snap.best.get(u["id"]),
            })
        phases.append({"id": ph["id"], "number": ph["number"], "title": ph["title"], "goal": ph["goal"],
                       "hours": ph["hours"], "modules": mods})
    return {"course_id": course_id or content.default_course, "pass_mark": content.pass_mark(course_id), "phases": phases,
            "certifications": content.certifications(course_id)}


def streak_days(db: Session, user_id: str, today: date) -> int:
    days = set(db.scalars(select(StudyLog.day).where(StudyLog.user_id == user_id, StudyLog.minutes > 0)))
    cursor = today if today in days else today - timedelta(days=1)
    n = 0
    while cursor in days:
        n += 1
        cursor -= timedelta(days=1)
    return n


def next_day(snap: Snapshot, content: ContentStore, unit: dict | None) -> dict | None:
    """What to do next: the first unfinished day in the current module's plan, with readable titles."""
    if unit is None or snap.status(unit["id"]) not in ("available", "in_progress"):
        return None
    mod = content.load_module(unit["id"])
    if not mod or not mod["plan"]:
        return None
    mid = unit["id"]
    days = plan_view(mod["plan"], snap.concepts.get(mid, set()), snap.exercises.get(mid, set()), mid in snap.passed)
    day = next((d for d in days if not d["done"]), None)
    if day is None:
        return None
    titles = {("concept", c["id"]): c["title"] for c in mod["concepts"]} | {("exercise", e["id"]): e["title"] for e in mod["exercises"]}
    for i in day["items"]:
        i["title"] = titles.get((i["kind"], i["id"])) or (mod["project"] or {}).get("title") or "Module project"
    return {**day, "module_id": mid, "days_total": len(days), "days_done": sum(d["done"] for d in days)}


def dashboard(db: Session, user_id: str, content: ContentStore, today: date, course_id: str | None = None) -> dict:
    snap = Snapshot(db, user_id, content, course_id)
    units = snap.units
    passed = [u for u in units if u["id"] in snap.passed]
    next_unit = next((u for u in units if u["id"] not in snap.passed), None)
    minutes_total = db.scalar(select(func.coalesce(func.sum(StudyLog.minutes), 0)).where(StudyLog.user_id == user_id)) or 0
    minutes_today = db.scalar(select(func.coalesce(func.sum(StudyLog.minutes), 0)).where(StudyLog.user_id == user_id, StudyLog.day == today)) or 0
    week_start = today - timedelta(days=6)
    week = {d: m for d, m in db.execute(select(StudyLog.day, func.sum(StudyLog.minutes))
                                         .where(StudyLog.user_id == user_id, StudyLog.day >= week_start).group_by(StudyLog.day))}
    return {
        "today": today.isoformat(),
        "streak_days": streak_days(db, user_id, today),
        "xp": snap.xp(),
        "units_passed": len(passed), "units_total": len(units),
        "hours_passed": sum(u["hours"] for u in passed), "hours_total": sum(u["hours"] for u in units),
        "minutes_total": int(minutes_total), "minutes_today": int(minutes_today),
        "last_7_days": [{"day": (week_start + timedelta(days=i)).isoformat(),
                         "minutes": int(week.get(week_start + timedelta(days=i), 0))} for i in range(7)],
        "next_unit": ({"id": next_unit["id"], "title": next_unit["title"],
                       "status": snap.status(next_unit["id"])} if next_unit else None),
        "course_id": course_id or content.default_course,
        "next_day": next_day(snap, content, next_unit),
    }

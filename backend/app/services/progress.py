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
    """A unit unlocks only when the previous unit's project has passed (score >= pass mark)."""
    units = content.units()
    for i, u in enumerate(units):
        if u["id"] == module_id:
            return i == 0 or module_passed(db, user_id, units[i - 1]["id"])
    return False


class Snapshot:
    """All progress needed for whole-course views, read in a fixed number of queries.
    Asking per module costs hundreds of round trips, which is seconds when the database is remote."""

    def __init__(self, db: Session, user_id: str, content: ContentStore):
        self.content = content
        self.units = content.units()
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
        self.read = set(db.scalars(select(ConceptRead.module_id).where(ConceptRead.user_id == user_id).distinct()))
        ids = [u["id"] for u in self.units]
        self.unlocked = {m for i, m in enumerate(ids) if i == 0 or ids[i - 1] in self.passed}

    def status(self, module_id: str) -> str:
        if module_id in self.passed:
            return "passed"
        if module_id not in self.unlocked:
            return "locked"
        if not self.content.has_content(module_id):
            return "coming_soon"
        touched = module_id in self.exercises or module_id in self.read or module_id in self.submissions
        return "in_progress" if touched else "available"

    def xp(self) -> int:
        return int(round(sum(u["hours"] * 10 * (1.25 if self.submissions[u["id"]] == 1 else 1.0)
                             for u in self.units if u["id"] in self.passed)))


def curriculum_view(db: Session, user_id: str, content: ContentStore) -> dict:
    snap = Snapshot(db, user_id, content)
    phases = []
    for ph in content.phases():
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
    return {"pass_mark": content.pass_mark, "phases": phases}


def streak_days(db: Session, user_id: str, today: date) -> int:
    days = set(db.scalars(select(StudyLog.day).where(StudyLog.user_id == user_id, StudyLog.minutes > 0)))
    cursor = today if today in days else today - timedelta(days=1)
    n = 0
    while cursor in days:
        n += 1
        cursor -= timedelta(days=1)
    return n


def dashboard(db: Session, user_id: str, content: ContentStore, today: date) -> dict:
    snap = Snapshot(db, user_id, content)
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
    }

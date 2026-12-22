"""Progress, gating and dashboard metrics. Pure functions over a DB session."""
from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..content import ContentStore
from ..models import ConceptRead, ExerciseAttempt, ProjectSubmission, StudyLog


def best_submission(db: Session, module_id: str) -> ProjectSubmission | None:
    return db.scalars(
        select(ProjectSubmission).where(ProjectSubmission.module_id == module_id)
        .order_by(ProjectSubmission.score.desc(), ProjectSubmission.id.desc())
    ).first()


def module_passed(db: Session, module_id: str) -> bool:
    return db.scalar(select(func.count()).select_from(ProjectSubmission)
                     .where(ProjectSubmission.module_id == module_id, ProjectSubmission.passed.is_(True))) > 0


def passed_exercises(db: Session, module_id: str) -> set[str]:
    return set(db.scalars(select(ExerciseAttempt.exercise_id)
                          .where(ExerciseAttempt.module_id == module_id, ExerciseAttempt.passed.is_(True))))


def failed_attempts(db: Session, module_id: str, exercise_id: str) -> int:
    return db.scalar(select(func.count()).select_from(ExerciseAttempt).where(
        ExerciseAttempt.module_id == module_id, ExerciseAttempt.exercise_id == exercise_id,
        ExerciseAttempt.passed.is_(False))) or 0


def is_unlocked(db: Session, content: ContentStore, module_id: str) -> bool:
    """A unit unlocks only when the previous unit's project has passed (score >= pass mark)."""
    units = content.units()
    for i, u in enumerate(units):
        if u["id"] == module_id:
            return i == 0 or module_passed(db, units[i - 1]["id"])
    return False


def unit_status(db: Session, content: ContentStore, module_id: str) -> str:
    if module_passed(db, module_id):
        return "passed"
    if not is_unlocked(db, content, module_id):
        return "locked"
    if not content.has_content(module_id):
        return "coming_soon"
    touched = (passed_exercises(db, module_id)
               or db.scalar(select(func.count()).select_from(ConceptRead).where(ConceptRead.module_id == module_id))
               or db.scalar(select(func.count()).select_from(ProjectSubmission).where(ProjectSubmission.module_id == module_id)))
    return "in_progress" if touched else "available"


def curriculum_view(db: Session, content: ContentStore) -> dict:
    phases = []
    for ph in content.phases():
        mods = []
        for u in ph["modules"]:
            best = best_submission(db, u["id"])
            ex_ids = content.exercise_ids(u["id"])
            done = passed_exercises(db, u["id"])
            mods.append({
                "id": u["id"], "title": u["title"], "hours": u["hours"], "kind": u["kind"],
                "status": unit_status(db, content, u["id"]),
                "has_content": content.has_content(u["id"]),
                "exercises_total": len(ex_ids), "exercises_passed": len([e for e in ex_ids if e in done]),
                "best_score": best.score if best else None,
            })
        phases.append({"id": ph["id"], "number": ph["number"], "title": ph["title"], "goal": ph["goal"],
                       "hours": ph["hours"], "modules": mods})
    return {"pass_mark": content.pass_mark, "phases": phases}


def streak_days(db: Session, today: date) -> int:
    days = set(db.scalars(select(StudyLog.day).where(StudyLog.minutes > 0)))
    cursor = today if today in days else today - timedelta(days=1)
    n = 0
    while cursor in days:
        n += 1
        cursor -= timedelta(days=1)
    return n


def xp(db: Session, content: ContentStore) -> int:
    total = 0.0
    for u in content.units():
        if not module_passed(db, u["id"]):
            continue
        base = u["hours"] * 10
        n_sub = db.scalar(select(func.count()).select_from(ProjectSubmission).where(ProjectSubmission.module_id == u["id"]))
        total += base * (1.25 if n_sub == 1 else 1.0)
    return int(round(total))


def dashboard(db: Session, content: ContentStore, today: date) -> dict:
    units = content.units()
    passed = [u for u in units if module_passed(db, u["id"])]
    next_unit = next((u for u in units if not module_passed(db, u["id"])), None)
    minutes_total = db.scalar(select(func.coalesce(func.sum(StudyLog.minutes), 0))) or 0
    minutes_today = db.scalar(select(func.coalesce(func.sum(StudyLog.minutes), 0)).where(StudyLog.day == today)) or 0
    week_start = today - timedelta(days=6)
    week = {d: m for d, m in db.execute(select(StudyLog.day, func.sum(StudyLog.minutes))
                                         .where(StudyLog.day >= week_start).group_by(StudyLog.day))}
    return {
        "today": today.isoformat(),
        "streak_days": streak_days(db, today),
        "xp": xp(db, content),
        "units_passed": len(passed), "units_total": len(units),
        "hours_passed": sum(u["hours"] for u in passed), "hours_total": sum(u["hours"] for u in units),
        "minutes_total": int(minutes_total), "minutes_today": int(minutes_today),
        "last_7_days": [{"day": (week_start + timedelta(days=i)).isoformat(),
                         "minutes": int(week.get(week_start + timedelta(days=i), 0))} for i in range(7)],
        "next_unit": ({"id": next_unit["id"], "title": next_unit["title"],
                       "status": unit_status(db, content, next_unit["id"])} if next_unit else None),
    }

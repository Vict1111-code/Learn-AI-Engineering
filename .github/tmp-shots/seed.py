"""Seed a local demo database: every AI Engineering unit passed except the ones we show, plus a little progress in m1.2."""
import sys, json
sys.path.insert(0, "backend")
from app.config import Settings
from app.main import create_app
from app import models
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
s = Settings()
create_app(s)  # creates the tables
eng = create_engine(s.database_url)
show = set(sys.argv[1].split(","))
cur = json.load(open("content/ai-engineering/curriculum.json"))
with Session(eng) as db:
    for ph in cur["phases"]:
        for m in ph["modules"]:
            if m["id"] not in show:
                db.add(models.ProjectSubmission(user_id="local", module_id=m["id"], repo_url="https://github.com/demo/demo", score=90, passed=True, report={}))
    db.add(models.ProjectSubmission(user_id="local", module_id="bc01", repo_url="https://github.com/demo/demo", score=90, passed=True, report={}))
    db.add(models.ConceptRead(user_id="local", module_id="m3.2", concept_id="c01"))
    db.add(models.ExerciseAttempt(user_id="local", module_id="m3.2", exercise_id="e01-scaled-dot-product", code="# demo", passed=True, tests_passed=6, tests_total=6))
    db.commit()
print("seeded")

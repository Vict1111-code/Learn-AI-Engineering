from __future__ import annotations

from datetime import date
from typing import Callable

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models
from .config import Settings
from .content import ContentStore
from .db import Base, make_engine, make_session_factory
from .schemas import AttemptIn, StudyLogIn, SubmitIn
from .services import audit as audit_svc
from .services import github_sync, progress


def create_app(settings: Settings | None = None, *, llm_factory: Callable | None = None,
               http_client_factory: Callable[[], httpx.AsyncClient] | None = None) -> FastAPI:
    s = settings or Settings()
    app = FastAPI(title="Learn AI Engineering", version="0.1.0")
    engine = make_engine(s.database_url)
    Base.metadata.create_all(engine)
    SessionLocal = make_session_factory(engine)
    content = ContentStore(s.content_dir)

    app.state.settings, app.state.content = s, content
    app.add_middleware(CORSMiddleware, allow_origins=s.cors_origins, allow_methods=["*"], allow_headers=["*"])

    def get_llm():
        if llm_factory:
            return llm_factory()
        if s.openai_api_key:
            return audit_svc.OpenAILLM(s.openai_api_key, s.openai_model)
        if s.anthropic_api_key:
            return audit_svc.AnthropicLLM(s.anthropic_api_key, s.anthropic_model)
        raise HTTPException(503, "AI audit is not configured. Set OPENAI_API_KEY on the server.")

    def new_http() -> httpx.AsyncClient:
        return http_client_factory() if http_client_factory else httpx.AsyncClient(timeout=30)

    # ---- dependencies --------------------------------------------------
    def get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    def current_user(request: Request):
        """Single-user mode. If PLATFORM_API_TOKEN is set it must be presented as a bearer token.
        This is the seam where real multi-user auth (OAuth, user ids on every row) goes later."""
        if s.api_token:
            auth = request.headers.get("authorization", "")
            if auth != f"Bearer {s.api_token}":
                raise HTTPException(401, "Missing or wrong API token.")
        return "me"

    def require_module(module_id: str, db: Session):
        if content.unit(module_id) is None:
            raise HTTPException(404, "Unknown module.")
        if not progress.is_unlocked(db, content, module_id):
            raise HTTPException(423, f"Locked. Pass the previous project with at least {s.pass_mark}/100 to unlock {module_id}.")
        if not content.has_content(module_id):
            raise HTTPException(404, "This module's content is not written yet.")

    api = lambda: Depends(current_user)  # noqa: E731

    @app.get("/api/health")
    def health():
        return {"ok": True}

    @app.get("/api/config", dependencies=[api()])
    def config():
        return {"pass_mark": s.pass_mark, "audit_configured": bool(s.openai_api_key or s.anthropic_api_key or llm_factory),
                "github_sync_configured": bool(s.github_token and s.solutions_repo),
                "solutions_repo": s.solutions_repo, "auth_required": bool(s.api_token)}

    @app.get("/api/curriculum", dependencies=[api()])
    def curriculum(db: Session = Depends(get_db)):
        return progress.curriculum_view(db, content)

    @app.get("/api/dashboard", dependencies=[api()])
    def dashboard(today: date | None = None, db: Session = Depends(get_db)):
        return progress.dashboard(db, content, today or date.today())

    @app.get("/api/modules/{module_id}", dependencies=[api()])
    def get_module(module_id: str, db: Session = Depends(get_db)):
        require_module(module_id, db)
        mod = content.load_module(module_id)
        done = progress.passed_exercises(db, module_id)
        for ex in mod["exercises"]:
            ex["passed"] = ex["id"] in done
            ex["failed_attempts"] = progress.failed_attempts(db, module_id, ex["id"])
            ex["solution_unlocked"] = ex["passed"] or ex["failed_attempts"] >= s.solution_reveal_after_failures
        mod["concepts_read"] = sorted(db.scalars(select(models.ConceptRead.concept_id)
                                                  .where(models.ConceptRead.module_id == module_id)))
        best = progress.best_submission(db, module_id)
        mod["best_score"] = best.score if best else None
        mod["passed"] = progress.module_passed(db, module_id)
        mod["pass_mark"] = s.pass_mark
        return mod

    @app.post("/api/modules/{module_id}/concepts/{concept_id}/read", dependencies=[api()])
    def mark_read(module_id: str, concept_id: str, db: Session = Depends(get_db)):
        require_module(module_id, db)
        mod = content.load_module(module_id)
        if concept_id not in {c["id"] for c in mod["concepts"]}:
            raise HTTPException(404, "Unknown concept.")
        exists = db.scalar(select(models.ConceptRead).where(models.ConceptRead.module_id == module_id,
                                                           models.ConceptRead.concept_id == concept_id))
        if not exists:
            db.add(models.ConceptRead(module_id=module_id, concept_id=concept_id))
            db.commit()
        return {"ok": True}

    @app.post("/api/modules/{module_id}/exercises/{ex_id}/attempts", dependencies=[api()])
    def record_attempt(module_id: str, ex_id: str, body: AttemptIn, db: Session = Depends(get_db)):
        require_module(module_id, db)
        if ex_id not in content.exercise_ids(module_id):
            raise HTTPException(404, "Unknown exercise.")
        a = models.ExerciseAttempt(module_id=module_id, exercise_id=ex_id, code=body.code, passed=body.passed,
                                   tests_passed=body.tests_passed, tests_total=body.tests_total)
        db.add(a)
        db.commit()
        fails = progress.failed_attempts(db, module_id, ex_id)
        return {"id": a.id, "passed": a.passed, "failed_attempts": fails,
                "solution_unlocked": a.passed or fails >= s.solution_reveal_after_failures}

    @app.get("/api/modules/{module_id}/exercises/{ex_id}/solution", dependencies=[api()])
    def reveal_solution(module_id: str, ex_id: str, db: Session = Depends(get_db)):
        require_module(module_id, db)
        if ex_id not in content.exercise_ids(module_id):
            raise HTTPException(404, "Unknown exercise.")
        fails = progress.failed_attempts(db, module_id, ex_id)
        if ex_id not in progress.passed_exercises(db, module_id) and fails < s.solution_reveal_after_failures:
            raise HTTPException(403, f"Try it first: the reference solution unlocks after {s.solution_reveal_after_failures} failed attempts "
                                     f"(you have {fails}) or once you pass.")
        return {"code": content.reference_solution(module_id, ex_id)}

    @app.post("/api/modules/{module_id}/exercises/{ex_id}/sync", dependencies=[api()])
    async def sync_exercise(module_id: str, ex_id: str, db: Session = Depends(get_db)):
        require_module(module_id, db)
        if ex_id not in content.exercise_ids(module_id):
            raise HTTPException(404, "Unknown exercise.")
        last = db.scalars(select(models.ExerciseAttempt).where(
            models.ExerciseAttempt.module_id == module_id, models.ExerciseAttempt.exercise_id == ex_id,
            models.ExerciseAttempt.passed.is_(True)).order_by(models.ExerciseAttempt.id.desc())).first()
        if last is None:
            raise HTTPException(409, "Pass the exercise tests before syncing it to GitHub.")
        client = new_http()
        try:
            res = await github_sync.push_solution(token=s.github_token, repo=s.solutions_repo, module_id=module_id,
                                                  exercise_id=ex_id, code=last.code, client=client)
        except github_sync.SyncError as e:
            raise HTTPException(e.status, str(e))
        finally:
            await client.aclose()
        last.synced_path = res["path"]
        db.commit()
        return res

    @app.post("/api/modules/{module_id}/submit", dependencies=[api()])
    async def submit_project(module_id: str, body: SubmitIn, db: Session = Depends(get_db)):
        require_module(module_id, db)
        mod = content.load_module(module_id)
        if not mod["project"] or not mod["project"].get("rubric"):
            raise HTTPException(404, "This module has no project to submit yet.")
        missing = [e for e in content.exercise_ids(module_id) if e not in progress.passed_exercises(db, module_id)]
        if missing:
            raise HTTPException(409, f"Finish all exercises before submitting the project. Not passed yet: {', '.join(missing)}")
        llm = get_llm()
        client = new_http()
        try:
            report = await audit_svc.audit_project(repo_url=body.repo_url, brief=mod["project"]["brief_markdown"],
                                                   rubric=mod["project"]["rubric"], pass_mark=s.pass_mark, llm=llm,
                                                   github_token=s.github_token, client=client)
        except audit_svc.AuditError as e:
            raise HTTPException(e.status, str(e))
        finally:
            await client.aclose()
        sub = models.ProjectSubmission(module_id=module_id, repo_url=body.repo_url, score=report["score"],
                                       passed=report["passed"], report=report)
        db.add(sub)
        db.commit()
        n = len(db.scalars(select(models.ProjectSubmission.id).where(models.ProjectSubmission.module_id == module_id)).all())
        return {"id": sub.id, "attempt_number": n, **report}

    @app.get("/api/modules/{module_id}/submissions", dependencies=[api()])
    def list_submissions(module_id: str, db: Session = Depends(get_db)):
        require_module(module_id, db)
        rows = db.scalars(select(models.ProjectSubmission).where(models.ProjectSubmission.module_id == module_id)
                          .order_by(models.ProjectSubmission.id.desc())).all()
        return [{"id": r.id, "repo_url": r.repo_url, "score": r.score, "passed": r.passed,
                 "created_at": r.created_at.isoformat(), "report": r.report} for r in rows]

    @app.post("/api/study-log", dependencies=[api()])
    def add_study(body: StudyLogIn, db: Session = Depends(get_db)):
        if body.module_id and content.unit(body.module_id) is None:
            raise HTTPException(404, "Unknown module.")
        row = models.StudyLog(day=body.day or date.today(), minutes=body.minutes, module_id=body.module_id, note=body.note)
        db.add(row)
        db.commit()
        return {"id": row.id}

    @app.get("/api/study-log", dependencies=[api()])
    def list_study(limit: int = 60, db: Session = Depends(get_db)):
        limit = max(1, min(limit, 500))
        rows = db.scalars(select(models.StudyLog).order_by(models.StudyLog.day.desc(), models.StudyLog.id.desc()).limit(limit)).all()
        return [{"id": r.id, "day": r.day.isoformat(), "minutes": r.minutes, "module_id": r.module_id, "note": r.note} for r in rows]

    return app


def app_factory() -> FastAPI:  # uvicorn --factory app.main:app_factory
    return create_app()

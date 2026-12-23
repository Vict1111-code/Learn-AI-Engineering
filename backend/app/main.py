from __future__ import annotations

import secrets
from datetime import date, timedelta
from typing import Callable

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import models
from .config import Settings
from .content import ContentStore
from .db import Base, make_engine, make_session_factory
from .schemas import AttemptIn, InviteIn, StudyLogIn, SubmitIn
from .services import audit as audit_svc
from .services import auth as auth_svc
from .services import github_sync, progress
from .services.auth import User


def create_app(settings: Settings | None = None, *, llm_factory: Callable | None = None,
               http_client_factory: Callable[[], httpx.AsyncClient] | None = None,
               verifier: auth_svc.SupabaseVerifier | None = None) -> FastAPI:
    s = settings or Settings()
    app = FastAPI(title="Learn AI Engineering", version="0.1.0")
    engine = make_engine(s.database_url)
    if engine.dialect.name == "sqlite":
        # Postgres tables come from supabase/migrations, which also turn on row-level security.
        Base.metadata.create_all(engine)
    if s.supabase_url and verifier is None:
        verifier = auth_svc.SupabaseVerifier(s.supabase_url)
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

    def current_user(request: Request, db: Session = Depends(get_db)) -> User:
        scheme, _, token = request.headers.get("authorization", "").partition(" ")
        token = token.strip() if scheme.lower() == "bearer" else ""
        if verifier:
            if not token:
                raise HTTPException(401, "Sign in to continue.")
            try:
                return auth_svc.authorize(verifier.claims(token), db, s.owner_emails)
            except auth_svc.AuthError as e:
                raise HTTPException(e.status, str(e))
        if s.api_token:
            if not secrets.compare_digest(token.encode(), s.api_token.encode()):
                raise HTTPException(401, "Missing or wrong API token.")
        elif s.hosted:
            raise HTTPException(503, "Sign-in is not configured on this server.")
        return auth_svc.LOCAL_USER

    def owner(user: User = Depends(current_user)) -> User:
        if not user.is_owner:
            raise HTTPException(403, "Only the owner can do this.")
        return user

    def require_module(module_id: str, user: User, db: Session):
        if content.unit(module_id) is None:
            raise HTTPException(404, "Unknown module.")
        if not progress.is_unlocked(db, user.id, content, module_id):
            raise HTTPException(423, f"Locked. Pass the previous project with at least {s.pass_mark}/100 to unlock {module_id}.")
        if not content.has_content(module_id):
            raise HTTPException(404, "This module's content is not written yet.")

    @app.get("/api/health")
    def health():
        return {"ok": True}

    @app.get("/api/config")
    def config(user: User = Depends(current_user)):
        return {"pass_mark": s.pass_mark, "audit_configured": bool(s.openai_api_key or s.anthropic_api_key or llm_factory),
                "github_sync_configured": bool(s.github_token and s.solutions_repo and user.is_owner),
                "solutions_repo": s.solutions_repo if user.is_owner else None, "auth_required": bool(verifier or s.api_token)}

    @app.get("/api/auth/config")
    def auth_config():
        """Public: tells the frontend how to sign in. The publishable key is meant to be public."""
        if verifier:
            return {"mode": "supabase", "url": s.supabase_url, "key": s.supabase_publishable_key}
        return {"mode": "token" if s.api_token else "none"}

    @app.get("/api/me")
    def me(user: User = Depends(current_user)):
        return {"id": user.id, "email": user.email, "role": user.role}

    @app.get("/api/members")
    def list_members(user: User = Depends(owner), db: Session = Depends(get_db)):
        rows = db.scalars(select(models.Member).order_by(models.Member.created_at)).all()
        return [{"email": r.email, "created_at": r.created_at.isoformat()} for r in rows]

    @app.post("/api/members")
    def invite_member(body: InviteIn, user: User = Depends(owner), db: Session = Depends(get_db)):
        email = body.email.strip().lower()
        if email in s.owner_emails:
            raise HTTPException(409, "That is an owner's address, so it already has access.")
        if not db.get(models.Member, email):
            db.add(models.Member(email=email, invited_by=user.email or user.id))
            db.commit()
        return {"email": email}

    @app.delete("/api/members/{email}")
    def remove_member(email: str, user: User = Depends(owner), db: Session = Depends(get_db)):
        row = db.get(models.Member, email.strip().lower())
        if row is None:
            raise HTTPException(404, "That person is not on the list.")
        db.delete(row)
        db.commit()
        return {"ok": True}

    def known_course(course: str | None = None) -> str:
        if course is None:
            return content.default_course
        if not content.has_course(course):
            raise HTTPException(404, "Unknown course.")
        return course

    @app.get("/api/courses")
    def courses(user: User = Depends(current_user)):
        return content.courses()

    @app.get("/api/curriculum")
    def curriculum(course: str = Depends(known_course), user: User = Depends(current_user), db: Session = Depends(get_db)):
        return progress.curriculum_view(db, user.id, content, course)

    @app.get("/api/dashboard")
    def dashboard(today: date | None = None, course: str = Depends(known_course), user: User = Depends(current_user), db: Session = Depends(get_db)):
        return progress.dashboard(db, user.id, content, today or date.today(), course)

    @app.get("/api/modules/{module_id}")
    def get_module(module_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
        require_module(module_id, user, db)
        mod = content.load_module(module_id)
        mod.pop("grader_notes")                          # the auditor's answer key stays on the server
        done = progress.passed_exercises(db, user.id, module_id)
        for ex in mod["exercises"]:
            ex["passed"] = ex["id"] in done
            ex["failed_attempts"] = progress.failed_attempts(db, user.id, module_id, ex["id"])
            ex["solution_unlocked"] = ex["passed"] or ex["failed_attempts"] >= s.solution_reveal_after_failures
        mod["concepts_read"] = sorted(db.scalars(select(models.ConceptRead.concept_id)
                                                  .where(models.ConceptRead.user_id == user.id, models.ConceptRead.module_id == module_id)))
        best = progress.best_submission(db, user.id, module_id)
        mod["best_score"] = best.score if best else None
        mod["passed"] = progress.module_passed(db, user.id, module_id)
        mod["pass_mark"] = s.pass_mark
        mod["plan"] = progress.plan_view(mod["plan"], set(mod["concepts_read"]), done, mod["passed"])
        return mod

    @app.post("/api/modules/{module_id}/concepts/{concept_id}/read")
    def mark_read(module_id: str, concept_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
        require_module(module_id, user, db)
        mod = content.load_module(module_id)
        if concept_id not in {c["id"] for c in mod["concepts"]}:
            raise HTTPException(404, "Unknown concept.")
        exists = db.scalar(select(models.ConceptRead).where(models.ConceptRead.user_id == user.id, models.ConceptRead.module_id == module_id,
                                                           models.ConceptRead.concept_id == concept_id))
        if not exists:
            db.add(models.ConceptRead(user_id=user.id, module_id=module_id, concept_id=concept_id))
            db.commit()
        return {"ok": True}

    @app.post("/api/modules/{module_id}/exercises/{ex_id}/attempts")
    def record_attempt(module_id: str, ex_id: str, body: AttemptIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
        require_module(module_id, user, db)
        if ex_id not in content.exercise_ids(module_id):
            raise HTTPException(404, "Unknown exercise.")
        a = models.ExerciseAttempt(user_id=user.id, module_id=module_id, exercise_id=ex_id, code=body.code, passed=body.passed,
                                   tests_passed=body.tests_passed, tests_total=body.tests_total)
        db.add(a)
        db.commit()
        fails = progress.failed_attempts(db, user.id, module_id, ex_id)
        return {"id": a.id, "passed": a.passed, "failed_attempts": fails,
                "solution_unlocked": a.passed or fails >= s.solution_reveal_after_failures}

    @app.get("/api/modules/{module_id}/exercises/{ex_id}/solution")
    def reveal_solution(module_id: str, ex_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
        require_module(module_id, user, db)
        if ex_id not in content.exercise_ids(module_id):
            raise HTTPException(404, "Unknown exercise.")
        fails = progress.failed_attempts(db, user.id, module_id, ex_id)
        if ex_id not in progress.passed_exercises(db, user.id, module_id) and fails < s.solution_reveal_after_failures:
            raise HTTPException(403, f"Try it first: the reference solution unlocks after {s.solution_reveal_after_failures} failed attempts "
                                     f"(you have {fails}) or once you pass.")
        return {"code": content.reference_solution(module_id, ex_id)}

    @app.post("/api/modules/{module_id}/exercises/{ex_id}/sync")
    async def sync_exercise(module_id: str, ex_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
        if not user.is_owner:
            raise HTTPException(403, "Pushing to GitHub uses the owner's solutions repo, so it is only available to the owner.")
        require_module(module_id, user, db)
        if ex_id not in content.exercise_ids(module_id):
            raise HTTPException(404, "Unknown exercise.")
        last = db.scalars(select(models.ExerciseAttempt).where(
            models.ExerciseAttempt.user_id == user.id, models.ExerciseAttempt.module_id == module_id, models.ExerciseAttempt.exercise_id == ex_id,
            models.ExerciseAttempt.passed.is_(True)).order_by(models.ExerciseAttempt.id.desc())).first()
        if last is None:
            raise HTTPException(409, "Pass the exercise tests before syncing it to GitHub.")
        client = new_http()
        try:
            res = await github_sync.push_solution(token=s.github_token, repo=s.solutions_repo, module_id=module_id,
                                                  exercise_id=ex_id, code=last.code, client=client,
                                                  filename=content.solution_filename(module_id, ex_id))
        except github_sync.SyncError as e:
            raise HTTPException(e.status, str(e))
        finally:
            await client.aclose()
        last.synced_path = res["path"]
        db.commit()
        return res

    @app.post("/api/modules/{module_id}/submit")
    async def submit_project(module_id: str, body: SubmitIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
        require_module(module_id, user, db)
        mod = content.load_module(module_id)
        if not mod["project"] or not mod["project"].get("rubric"):
            raise HTTPException(404, "This module has no project to submit yet.")
        missing = [e for e in content.exercise_ids(module_id) if e not in progress.passed_exercises(db, user.id, module_id)]
        if missing:
            raise HTTPException(409, f"Finish all exercises before submitting the project. Not passed yet: {', '.join(missing)}")
        if not user.is_owner:
            since = models.utcnow() - timedelta(days=1)
            used = db.scalar(select(func.count()).select_from(models.ProjectSubmission).where(
                models.ProjectSubmission.user_id == user.id, models.ProjectSubmission.created_at >= since)) or 0
            if used >= s.member_audits_per_day:
                raise HTTPException(429, f"You have used today's {s.member_audits_per_day} audits. Try again tomorrow.")
        llm = get_llm()
        client = new_http()
        try:
            report = await audit_svc.audit_project(repo_url=body.repo_url, brief=mod["project"]["brief_markdown"],
                                                   rubric=mod["project"]["rubric"], pass_mark=s.pass_mark, llm=llm,
                                                   # The server's token can read the owner's private repos, so members only get public ones.
                                                   github_token=s.github_token if user.is_owner else None, client=client,
                                                   grader_notes=mod["grader_notes"])
        except audit_svc.AuditError as e:
            raise HTTPException(e.status, str(e))
        finally:
            await client.aclose()
        sub = models.ProjectSubmission(user_id=user.id, module_id=module_id, repo_url=body.repo_url, score=report["score"],
                                       passed=report["passed"], report=report)
        db.add(sub)
        db.commit()
        n = len(db.scalars(select(models.ProjectSubmission.id).where(models.ProjectSubmission.user_id == user.id, models.ProjectSubmission.module_id == module_id)).all())
        return {"id": sub.id, "attempt_number": n, **report}

    @app.get("/api/modules/{module_id}/submissions")
    def list_submissions(module_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
        require_module(module_id, user, db)
        rows = db.scalars(select(models.ProjectSubmission).where(models.ProjectSubmission.user_id == user.id, models.ProjectSubmission.module_id == module_id)
                          .order_by(models.ProjectSubmission.id.desc())).all()
        return [{"id": r.id, "repo_url": r.repo_url, "score": r.score, "passed": r.passed,
                 "created_at": r.created_at.isoformat(), "report": r.report} for r in rows]

    @app.post("/api/study-log")
    def add_study(body: StudyLogIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
        if body.module_id and content.unit(body.module_id) is None:
            raise HTTPException(404, "Unknown module.")
        row = models.StudyLog(user_id=user.id, day=body.day or date.today(), minutes=body.minutes, module_id=body.module_id, note=body.note)
        db.add(row)
        db.commit()
        return {"id": row.id}

    @app.get("/api/study-log")
    def list_study(limit: int = 60, user: User = Depends(current_user), db: Session = Depends(get_db)):
        limit = max(1, min(limit, 500))
        rows = db.scalars(select(models.StudyLog).where(models.StudyLog.user_id == user.id).order_by(models.StudyLog.day.desc(), models.StudyLog.id.desc()).limit(limit)).all()
        return [{"id": r.id, "day": r.day.isoformat(), "minutes": r.minutes, "module_id": r.module_id, "note": r.note} for r in rows]

    return app


def app_factory() -> FastAPI:  # uvicorn --factory app.main:app_factory
    return create_app()

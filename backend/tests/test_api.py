from conftest import FakeLLM, pass_all_exercises

REPO = "https://github.com/me/proj"
FULL = {"pipeline": 25, "correctness": 25, "transparency": 15, "tests": 15, "structure": 10, "docs": 10}


def test_health_and_config(make_client):
    c = make_client()
    assert c.get("/api/health").json() == {"ok": True}
    cfg = c.get("/api/config").json()
    assert cfg["pass_mark"] == 80 and cfg["github_sync_configured"] is True and cfg["audit_configured"] is False


def test_token_required_when_configured(make_client):
    c = make_client(token="secret")
    assert c.get("/api/curriculum").status_code == 401
    assert c.get("/api/curriculum", headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert c.get("/api/curriculum", headers={"Authorization": "Bearer secret"}).status_code == 200
    assert c.get("/api/health").status_code == 200


def test_curriculum_initial_states(make_client):
    c = make_client()
    cur = c.get("/api/curriculum").json()
    assert cur["pass_mark"] == 80
    mods = {m["id"]: m for ph in cur["phases"] for m in ph["modules"]}
    assert mods["m0.1"]["status"] == "available" and mods["m0.1"]["exercises_total"] == 5
    assert mods["m0.2"]["status"] == "locked" and mods["m1.1"]["status"] == "locked"


def test_locked_module_is_refused(make_client):
    c = make_client()
    assert c.get("/api/modules/m0.2").status_code == 423
    assert c.get("/api/modules/nope").status_code == 404


def test_module_payload_hides_reference_solution(make_client):
    c = make_client()
    mod = c.get("/api/modules/m0.1").json()
    assert len(mod["concepts"]) == 5 and mod["project"]["rubric"]["pass_mark"] == 80
    blob = str(mod)
    assert "reference.py" not in blob and "np.round(np.asarray(prices" not in blob


def test_solution_unlocks_after_two_failures_only(make_client):
    c = make_client()
    url = "/api/modules/m0.1/exercises/e01-vat-prices"
    assert c.get(url + "/solution").status_code == 403
    for _ in range(2):
        r = c.post(url + "/attempts", json={"code": "x", "passed": False})
    assert r.json()["solution_unlocked"] is True
    assert "def add_vat" in c.get(url + "/solution").json()["code"]


def test_attempt_validation_and_unknown_exercise(make_client):
    c = make_client()
    assert c.post("/api/modules/m0.1/exercises/zzz/attempts", json={"code": "x", "passed": True}).status_code == 404
    assert c.post("/api/modules/m0.1/exercises/e01-vat-prices/attempts", json={"passed": True}).status_code == 422


def test_cannot_submit_before_exercises_done(make_client):
    c = make_client(llm=FakeLLM(FULL))
    r = c.post("/api/modules/m0.1/submit", json={"repo_url": REPO})
    assert r.status_code == 409 and "e01-vat-prices" in r.json()["detail"]


def test_submit_pass_unlocks_next_module(make_client):
    llm = FakeLLM(FULL)
    c = make_client(llm=llm)
    pass_all_exercises(c)
    r = c.post("/api/modules/m0.1/submit", json={"repo_url": REPO})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["score"] == 100 and body["passed"] is True and body["attempt_number"] == 1
    # untrusted repo content is delimited and the .env / binary files were never sent to the model
    user_prompt = llm.calls[0][1]
    assert "salesclean/clean.py" in user_prompt and ".env" not in user_prompt and "logo.png" not in user_prompt
    assert "UNTRUSTED" in llm.calls[0][0] or "untrusted" in llm.calls[0][0]
    cur = c.get("/api/curriculum").json()
    mods = {m["id"]: m for ph in cur["phases"] for m in ph["modules"]}
    assert mods["m0.1"]["status"] == "passed"
    assert mods["m0.2"]["status"] != "locked"
    assert c.get("/api/dashboard").json()["xp"] == int(10 * 10 * 1.25)


def test_failing_score_blocks_next_module_and_resubmission_works(make_client):
    low = dict(FULL, pipeline=10, correctness=10, tests=5)   # 100-15-15-10 = 60
    holder = {"llm": FakeLLM(low)}
    c = make_client(llm=holder["llm"])
    pass_all_exercises(c)
    r = c.post("/api/modules/m0.1/submit", json={"repo_url": REPO}).json()
    assert r["score"] == 60 and r["passed"] is False
    assert c.get("/api/modules/m0.2").status_code == 423
    # resubmit with a better result
    holder["llm"].points_by_id = dict(FULL, pipeline=22, correctness=22, tests=15)   # 94
    r2 = c.post("/api/modules/m0.1/submit", json={"repo_url": REPO}).json()
    assert r2["passed"] is True and r2["attempt_number"] == 2
    subs = c.get("/api/modules/m0.1/submissions").json()
    assert [s["score"] for s in subs] == [94, 60]
    # second-attempt pass earns no first-try bonus
    assert c.get("/api/dashboard").json()["xp"] == 100


def test_exactly_pass_mark_passes_and_just_below_fails(make_client):
    c = make_client(llm=FakeLLM(dict(FULL, pipeline=5, correctness=15)))   # 100-20-10 = 70
    pass_all_exercises(c)
    assert c.post("/api/modules/m0.1/submit", json={"repo_url": REPO}).json()["score"] == 70
    c2 = make_client(llm=FakeLLM(dict(FULL, pipeline=15, correctness=15)))  # 80 exactly
    pass_all_exercises(c2)
    r = c2.post("/api/modules/m0.1/submit", json={"repo_url": REPO}).json()
    assert r["score"] == 80 and r["passed"] is True
    c3 = make_client(llm=FakeLLM(dict(FULL, pipeline=15, correctness=15, docs=9)))  # 79
    pass_all_exercises(c3)
    r = c3.post("/api/modules/m0.1/submit", json={"repo_url": REPO}).json()
    assert r["score"] == 79 and r["passed"] is False


def test_model_cannot_exceed_rubric_maximums(make_client):
    greedy = {k: 999 for k in FULL}
    greedy["bogus_criterion"] = 500
    c = make_client(llm=FakeLLM(greedy))
    pass_all_exercises(c)
    r = c.post("/api/modules/m0.1/submit", json={"repo_url": REPO}).json()
    assert r["score"] == 100
    assert {x["id"] for x in r["criteria"]} == set(FULL)


def test_negative_and_garbage_points_are_clamped(make_client):
    c = make_client(llm=FakeLLM(dict(FULL, pipeline=-50, tests="lots")))
    pass_all_exercises(c)
    r = c.post("/api/modules/m0.1/submit", json={"repo_url": REPO}).json()
    assert r["score"] == 100 - 25 - 15


def test_malformed_model_output_is_a_clean_error(make_client):
    c = make_client(llm=FakeLLM(raw="I think it is great!"))
    pass_all_exercises(c)
    r = c.post("/api/modules/m0.1/submit", json={"repo_url": REPO})
    assert r.status_code == 502 and "JSON" in r.json()["detail"]
    assert c.get("/api/modules/m0.1/submissions").json() == []


def test_audit_not_configured_gives_503(make_client):
    c = make_client()
    pass_all_exercises(c)
    assert c.post("/api/modules/m0.1/submit", json={"repo_url": REPO}).status_code == 503



def test_non_github_urls_rejected(make_client):
    c = make_client(llm=FakeLLM(FULL))
    pass_all_exercises(c)
    for bad in ["http://169.254.169.254/latest", "https://evil.example.com/me/proj", "file:///etc/passwd", "not a url"]:
        r = c.post("/api/modules/m0.1/submit", json={"repo_url": bad})
        assert r.status_code == 400, bad


def test_missing_repo_is_404_not_a_score(make_client):
    c = make_client(llm=FakeLLM(FULL))
    pass_all_exercises(c)
    r = c.post("/api/modules/m0.1/submit", json={"repo_url": "https://github.com/me/missing"})
    assert r.status_code == 404
    assert c.get("/api/modules/m0.1/submissions").json() == []


def test_sync_requires_passed_exercise_then_pushes(make_client):
    c = make_client()
    url = "/api/modules/m0.1/exercises/e01-vat-prices"
    assert c.post(url + "/sync").status_code == 409
    c.post(url + "/attempts", json={"code": "def add_vat(): ...", "passed": True})
    r = c.post(url + "/sync")
    assert r.status_code == 200 and r.json()["path"] == "m0.1/e01-vat-prices/solution.py" and r.json()["created"] is True
    assert c.gh.stored["m0.1/e01-vat-prices/solution.py"] == "def add_vat(): ..."
    assert c.post(url + "/sync").json()["created"] is False   # second push updates, using the existing sha


def test_sync_not_configured(tmp_path):
    from app.config import Settings, REPO_ROOT
    from app.main import create_app
    from fastapi.testclient import TestClient
    s = Settings(database_url=f"sqlite:///{tmp_path}/x.db", content_dir=REPO_ROOT / "content", api_token=None,
                 github_token=None, solutions_repo=None, anthropic_api_key=None)
    c = TestClient(create_app(s))
    url = "/api/modules/m0.1/exercises/e01-vat-prices"
    c.post(url + "/attempts", json={"code": "x", "passed": True})
    r = c.post(url + "/sync")
    assert r.status_code == 503 and "GITHUB_TOKEN" in r.json()["detail"]


def test_study_log_streak_and_dashboard(make_client):
    c = make_client()
    for d in ["2026-12-20", "2026-12-21", "2026-12-22"]:
        assert c.post("/api/study-log", json={"day": d, "minutes": 90, "module_id": "m0.1"}).status_code == 200
    c.post("/api/study-log", json={"day": "2026-12-18", "minutes": 30})
    d = c.get("/api/dashboard", params={"today": "2026-12-22"}).json()
    assert d["streak_days"] == 3 and d["minutes_total"] == 300 and d["minutes_today"] == 90
    assert d["last_7_days"][-1] == {"day": "2026-12-22", "minutes": 90}
    # streak survives "not yet studied today"
    assert c.get("/api/dashboard", params={"today": "2026-12-23"}).json()["streak_days"] == 3
    assert c.get("/api/dashboard", params={"today": "2026-12-24"}).json()["streak_days"] == 0


def test_study_log_validation(make_client):
    c = make_client()
    assert c.post("/api/study-log", json={"minutes": 0}).status_code == 422
    assert c.post("/api/study-log", json={"minutes": 5000}).status_code == 422
    assert c.post("/api/study-log", json={"minutes": 5, "module_id": "zzz"}).status_code == 404


def test_concept_read_is_idempotent(make_client):
    c = make_client()
    for _ in range(2):
        assert c.post("/api/modules/m0.1/concepts/c01/read").status_code == 200
    assert c.get("/api/modules/m0.1").json()["concepts_read"] == ["c01"]
    assert c.post("/api/modules/m0.1/concepts/zz/read").status_code == 404


def test_solution_path_rejects_traversal_components():
    import pytest
    from app.services.github_sync import SyncError, solution_path

    assert solution_path("m0.1", "e01-x") == "m0.1/e01-x/solution.py"
    for bad in ("..", ".", "a/b", "", "a b"):
        with pytest.raises(SyncError):
            solution_path(bad, "e01")
        with pytest.raises(SyncError):
            solution_path("m0.1", bad)


def test_database_url_normalisation_and_serverless_default(monkeypatch):
    from app.config import default_database_url
    from app.db import normalize_url

    assert normalize_url("postgres://u:p@h:5432/d") == "postgresql+psycopg://u:p@h:5432/d"
    assert normalize_url("postgresql://u:p@h/d") == "postgresql+psycopg://u:p@h/d"
    assert normalize_url("sqlite:///x.db") == "sqlite:///x.db"
    monkeypatch.delenv("VERCEL", raising=False)
    assert default_database_url() == "sqlite:///./platform.db"
    monkeypatch.setenv("VERCEL", "1")
    assert default_database_url() == "sqlite:////tmp/platform.db"


def test_postgres_engine_is_safe_behind_a_transaction_pooler(monkeypatch):
    import app.db as db

    seen = {}
    monkeypatch.setattr(db, "create_engine", lambda url, **kw: seen.update(url=url, **kw))
    db.make_engine("postgresql://u:p@pooler:6543/postgres")
    assert seen["url"].startswith("postgresql+psycopg://")
    assert seen["poolclass"].__name__ == "NullPool"
    assert seen["connect_args"] == {"prepare_threshold": None}


def test_course_views_use_a_fixed_number_of_queries(tmp_path):
    """Per-module queries made the curriculum page take 15 s against a remote database."""
    from fastapi.testclient import TestClient
    from sqlalchemy import event
    from sqlalchemy.engine import Engine

    from app.config import Settings
    from app.main import create_app

    client = TestClient(create_app(Settings(database_url=f"sqlite:///{tmp_path}/q.db", api_token=None)))
    seen = []
    listener = lambda *a: seen.append(a[2])  # noqa: E731
    event.listen(Engine, "before_cursor_execute", listener)
    try:
        for path in ("/api/curriculum", "/api/dashboard"):
            seen.clear()
            assert client.get(path).status_code == 200
            assert len(seen) <= 8, f"{path} ran {len(seen)} queries"
    finally:
        event.remove(Engine, "before_cursor_execute", listener)


def test_project_units_serve_their_files_but_not_the_reference():
    from app.config import REPO_ROOT
    from app.content import ContentStore

    p1 = ContentStore(REPO_ROOT / "content").load_module("p1")
    assert p1["kind"] == "project" and p1["exercises"] == []
    assert [f["name"] for f in p1["project"]["files"]] == ["check_submission.py", "make_data.py"]
    assert "Reference solution for Project 1" not in str(p1)
    m = ContentStore(REPO_ROOT / "content").load_module("m1.1")
    assert m["kind"] == "module" and m["project"]["files"] == []


def test_data_files_are_shortened_for_the_audit():
    import asyncio
    import base64

    import httpx

    from app.services import audit

    big = base64.b64encode(b"x" * 11_000).decode()

    def handler(req):
        if "/git/trees/" in req.url.path:
            return httpx.Response(200, json={"tree": [{"type": "blob", "path": p, "size": 11_000} for p in ("a.csv", "b.py")]})
        if "/contents/" in req.url.path:
            return httpx.Response(200, json={"content": big})
        return httpx.Response(200, json={"default_branch": "main"})

    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
            return await audit.fetch_repo_files(audit.parse_repo_url("https://github.com/o/r"), None, c)

    files, _ = asyncio.run(go())
    assert {p: len(t) for p, t in files} == {"a.csv": audit.MAX_DATA_CHARS, "b.py": 11_000}


def test_every_ready_module_loads():
    """The page of a module fails completely if any of its files cannot be parsed."""
    from app.config import REPO_ROOT
    from app.content import ContentStore

    store = ContentStore(REPO_ROOT / "content")
    ready = [u for u in store.units() if u["status"] == "ready"]
    assert len(ready) >= 12
    for u in ready:
        m = store.load_module(u["id"])
        assert m["title"] and m["project"]["rubric"]["criteria"], u["id"]
        assert m["concepts"] and all(c["title"] and c["markdown"] for c in m["concepts"]), u["id"]


def test_only_pytorch_exercises_run_on_the_learners_computer():
    from app.config import REPO_ROOT
    from app.content import ContentStore

    store = ContentStore(REPO_ROOT / "content")
    assert {e["runtime"] for e in store.list_exercises("m2.2")} == {"browser"}
    for u in store.units():
        for e in store.list_exercises(u["id"]):
            assert (e["runtime"] == "local") == ("import torch" in e["test_code"]), (u["id"], e["id"])
    assert any("import torch" in p.read_text() for p in store.root.rglob("exercises/*/test_solution.py"))


def test_project_2_serves_its_files_but_not_the_reference():
    from app.config import REPO_ROOT
    from app.content import ContentStore

    p2 = ContentStore(REPO_ROOT / "content").load_module("p2")
    assert p2["kind"] == "project" and [f["name"] for f in p2["project"]["files"]] == ["check_submission.py", "data.py"]
    assert "Reference solution for Project 2" not in str(p2)

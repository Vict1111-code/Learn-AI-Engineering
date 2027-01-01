"""Several courses in one platform: separate gates and progress, a daily plan, terminal exercises, a hidden answer key."""
from conftest import FakeLLM, pass_all_exercises

CY = "?course=ai-cybersecurity"
REPO = "https://github.com/me/proj"
FULL = {"check": 25, "fix": 15, "findings": 20, "story": 10, "plain-words": 10, "page-load": 10, "network-map": 5, "repo": 5}


def states(c, course=""):
    return {m["id"]: m["status"] for ph in c.get(f"/api/curriculum{course}").json()["phases"] for m in ph["modules"]}


def test_both_courses_are_listed_and_unknown_ones_refused(make_client):
    c = make_client()
    assert [x["id"] for x in c.get("/api/courses").json()] == ["ai-engineering", "ai-cybersecurity", "blockchain"]
    assert c.get("/api/curriculum?course=nope").status_code == 404
    assert c.get("/api/dashboard?course=nope").status_code == 404


def test_each_course_starts_open_and_has_its_own_lock(make_client):
    c = make_client(llm=FakeLLM(FULL))
    assert states(c)["m0.1"] == states(c, CY)["cy01"] == states(c, "?course=blockchain")["bc01"] == "available"
    assert "cy01" not in states(c) and "m0.1" not in states(c, CY)
    before = states(c)
    pass_all_exercises(c, "cy01")
    assert c.post("/api/modules/cy01/submit", json={"repo_url": REPO}).json()["passed"] is True
    assert states(c, CY)["cy01"] == "passed"
    assert states(c) == before                          # nothing opens in the other course
    assert c.get("/api/modules/cy02").json()["scratchpad"] == "python"
    assert c.get("/api/modules/cy03").status_code == 423


def test_79_keeps_the_next_module_locked(make_client):
    c = make_client(llm=FakeLLM({**FULL, "check": 4}))
    pass_all_exercises(c, "cy01")
    r = c.post("/api/modules/cy01/submit", json={"repo_url": REPO}).json()
    assert r["score"] == 79 and r["passed"] is False
    assert states(c, CY)["cy01"] != "passed" and c.get("/api/modules/cy02").status_code == 423


def test_terminal_exercises_reach_the_browser_without_their_answers(make_client):
    c = make_client()
    exs = c.get("/api/modules/cy01").json()["exercises"]
    assert {e["kind"] for e in exs} == {"shell"}
    e2 = next(e for e in exs if e["id"] == "e02-read-the-login-log")
    assert len(e2["shell"]["cases"]) == 2 and "reference" not in str(e2)
    assert 'grep -c "Failed password" auth.log\ngrep' not in str(exs)
    url = "/api/modules/cy01/exercises/e02-read-the-login-log"
    for _ in range(2):
        c.post(url + "/attempts", json={"code": "x", "passed": False})
    assert "uniq -c" in c.get(url + "/solution").json()["code"]


def test_terminal_solutions_are_saved_as_shell_scripts(make_client):
    c = make_client()
    url = "/api/modules/cy01/exercises/e01-open-a-case-folder"
    c.post(url + "/attempts", json={"code": "mkdir case\n", "passed": True})
    assert c.post(url + "/sync").status_code == 200
    (path, code), = c.gh.stored.items()
    assert path.endswith("solution.sh") and "mkdir case" in code


def test_daily_plan_follows_progress(make_client):
    c = make_client()
    day = c.get(f"/api/dashboard{CY}").json()["next_day"]
    assert (day["day"], day["module_id"], day["days_done"], day["days_total"]) == (1, "cy01", 0, 6)
    for x in ("c01", "c02"):
        c.post(f"/api/modules/cy01/concepts/{x}/read")
    assert c.get(f"/api/dashboard{CY}").json()["next_day"]["day"] == 1        # the exercise is still open
    c.post("/api/modules/cy01/exercises/e01-open-a-case-folder/attempts", json={"code": "x", "passed": True})
    assert c.get(f"/api/dashboard{CY}").json()["next_day"]["day"] == 2
    assert [d["done"] for d in c.get("/api/modules/cy01").json()["plan"]] == [True] + [False] * 5
    first = c.get("/api/dashboard").json()["next_day"]                          # the first course has its own days
    assert (first["day"], first["module_id"], first["days_done"]) == (1, "m0.1", 0)
    assert 4 <= first["days_total"] <= 6


def test_a_day_of_project_work_is_done_when_the_project_passes():
    from app.services.progress import plan_view
    plan = [{"day": 1, "title": "a", "concepts": ["c01"]}, {"day": 2, "title": "project, part one"},
            {"day": 3, "title": "project, part two", "project": True}]
    assert [d["done"] for d in plan_view(plan, {"c01"}, set(), passed=False)] == [True, False, False]
    assert [d["done"] for d in plan_view(plan, {"c01"}, set(), passed=True)] == [True, True, True]


def test_answer_key_goes_to_the_auditor_and_never_to_the_learner(make_client):
    llm = FakeLLM(FULL)
    c = make_client(llm=llm)
    assert "grader_notes" not in str(c.get("/api/modules/cy01").json()) and "failed logins 58" not in str(c.get("/api/modules/cy01").json())
    pass_all_exercises(c, "cy01")
    r = c.post("/api/modules/cy01/submit", json={"repo_url": REPO})
    assert "failed logins 58" in llm.calls[0][1] and "Never reveal" in llm.calls[0][1]
    assert "failed logins 58" not in r.text


def test_each_course_lists_outside_certifications(make_client):
    c = make_client()
    for course in ("ai-engineering", "ai-cybersecurity", "blockchain"):
        certs = c.get(f"/api/curriculum?course={course}").json()["certifications"]
        assert certs and all(x["url"].startswith("https://") and x["checked"] for x in certs)

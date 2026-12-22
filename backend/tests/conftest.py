import base64
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings, REPO_ROOT
from app.main import create_app


class FakeLLM:
    def __init__(self, points_by_id=None, raw=None):
        self.points_by_id = points_by_id
        self.raw = raw
        self.calls = []

    async def complete(self, system, user):
        self.calls.append((system, user))
        if self.raw is not None:
            return self.raw
        crit = [{"id": k, "points": v, "evidence": "main.py", "feedback": "ok"} for k, v in self.points_by_id.items()]
        return "Here you go:\n" + json.dumps({"summary": "s", "expected": ["a"], "covered": ["b"], "missing": [],
                                               "red_flags": [], "criteria": crit, "next_steps": ["n"]})


def fake_github(requests_log=None):
    """A tiny in-memory GitHub: one repo with two files, plus a contents PUT endpoint."""
    files = {"salesclean/clean.py": "def clean(): pass\n", "README.md": "# hi\n"}
    stored = {}

    def handler(request: httpx.Request) -> httpx.Response:
        if requests_log is not None:
            requests_log.append((request.method, request.url.path))
        p = request.url.path
        if request.method == "GET" and p == "/repos/me/proj":
            return httpx.Response(200, json={"default_branch": "main"})
        if request.method == "GET" and p == "/repos/me/proj/git/trees/main":
            return httpx.Response(200, json={"tree": [
                {"type": "blob", "path": k, "size": len(v)} for k, v in files.items()] + [
                {"type": "blob", "path": ".env", "size": 10}, {"type": "blob", "path": "logo.png", "size": 10}]})
        if request.method == "GET" and p.startswith("/repos/me/proj/contents/"):
            name = p.split("/contents/", 1)[1]
            if name in files:
                return httpx.Response(200, json={"content": base64.b64encode(files[name].encode()).decode()})
            return httpx.Response(404, json={})
        if p.startswith("/repos/me/solutions/contents/"):
            name = p.split("/contents/", 1)[1]
            if request.method == "GET":
                return httpx.Response(200, json={"sha": "abc"}) if name in stored else httpx.Response(404, json={})
            if request.method == "PUT":
                body = json.loads(request.content)
                stored[name] = base64.b64decode(body["content"]).decode()
                return httpx.Response(201 if "sha" not in body else 200, json={"content": {"html_url": f"https://github.com/me/solutions/blob/main/{name}"}})
        if p == "/repos/me/missing":
            return httpx.Response(404, json={})
        return httpx.Response(404, json={})

    handler.stored = stored
    return handler


@pytest.fixture
def make_client(tmp_path):
    def _make(llm=None, token=None, github_handler=None, **overrides):
        s = Settings(database_url=f"sqlite:///{tmp_path}/t.db", content_dir=REPO_ROOT / "content", api_token=token,
                     github_token="ghp_fake", solutions_repo="me/solutions", anthropic_api_key=None, **overrides)
        handler = github_handler or fake_github()
        app = create_app(s, llm_factory=(lambda: llm) if llm else None,
                         http_client_factory=lambda: httpx.AsyncClient(transport=httpx.MockTransport(handler)))
        c = TestClient(app)
        c.gh = handler
        return c
    return _make


def pass_all_exercises(client, module_id="m0.1"):
    mod = client.get(f"/api/modules/{module_id}").json()
    for ex in mod["exercises"]:
        r = client.post(f"/api/modules/{module_id}/exercises/{ex['id']}/attempts",
                        json={"code": "# solved", "passed": True, "tests_passed": 3, "tests_total": 3})
        assert r.status_code == 200

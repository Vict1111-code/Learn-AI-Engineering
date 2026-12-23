"""Learners connect their own GitHub account. GitHub is faked, but the app's signatures and permissions are really checked."""
import base64
import json
from types import SimpleNamespace
from urllib.parse import parse_qs, unquote, urlparse

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from app.config import REPO_ROOT, Settings, parse_emails
from app.main import create_app
from app.services.auth import SupabaseVerifier
from conftest import FakeLLM, pass_all_exercises
from test_auth import FRIEND, KEY, OWNER, URL, auth

RSA = rsa.generate_private_key(public_exponent=65537, key_size=2048)
PEM = RSA.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()).decode()
SECRET = "s" * 40
EX = "/api/modules/m0.1/exercises/e01-vat-prices"
FULL = {"pipeline": 25, "correctness": 25, "transparency": 15, "tests": 15, "structure": 10, "docs": 10}


class FakeGitHub:
    """Accounts, installations and repos, with tokens that only open what they were made for."""
    def __init__(self):
        self.people = {"code-ada": (7, "ada"), "code-bob": (8, "bob")}
        self.installs = {"ada": SimpleNamespace(id=70, account=7, repos=["solutions", "private-project"], suspended=None)}
        self.files, self.commits, self.tokens, self.revoked, self.conflicts = {}, [], {}, [], 0

    def app_signed(self, r):
        jwt.decode(r.headers["authorization"].removeprefix("Bearer "), RSA.public_key(), algorithms=["RS256"], issuer="Iv1.app")

    def __call__(self, r: httpx.Request) -> httpx.Response:
        p, body = r.url.path, json.loads(r.content or b"{}")
        bearer = r.headers.get("authorization", "").removeprefix("Bearer ")
        if p == "/login/oauth/access_token":
            ok = body["client_secret"] == SECRET and body["code"] in self.people
            return httpx.Response(200, json={"access_token": "user-" + body["code"]} if ok else {"error": "bad_verification_code"})
        if p == "/user":
            i, login = self.people[bearer.removeprefix("user-")]
            return httpx.Response(200, json={"id": i, "login": login})
        if p == "/applications/Iv1.app/token":
            self.revoked.append(body["access_token"])
            return httpx.Response(204)
        if p == "/app":
            self.app_signed(r)
            return httpx.Response(200, json={"slug": "learn-app"})
        if p.startswith("/users/") and p.endswith("/installation"):
            self.app_signed(r)
            x = self.installs.get(p.split("/")[2])
            return httpx.Response(200, json={"id": x.id, "account": {"id": x.account}, "suspended_at": x.suspended,
                                             "html_url": f"https://github.com/settings/installations/{x.id}"}) if x else httpx.Response(404, json={})
        if p.startswith("/app/installations/"):
            self.app_signed(r)
            login, x = next(((k, v) for k, v in self.installs.items() if str(v.id) == p.split("/")[3]), (None, None))
            if x is None:
                return httpx.Response(404, json={})
            if r.method == "DELETE":
                del self.installs[login]
                return httpx.Response(204)
            repos = body.get("repositories")
            if repos and not set(repos) <= set(x.repos):
                return httpx.Response(422, json={})
            t = f"ghs_{len(self.tokens)}"
            self.tokens[t] = ([f"{login}/{n}" for n in repos or x.repos], body["permissions"]["contents"])
            return httpx.Response(201, json={"token": t})
        repos, access = self.tokens.get(bearer, ([], None))
        if p == "/installation/repositories":
            return httpx.Response(200, json={"repositories": [{"full_name": n, "private": n.endswith("project")} for n in repos]})
        repo = "/".join(p.split("/")[2:4])
        if repo not in repos:
            return httpx.Response(404, json={})
        rest = p.split("/", 4)[4] if p.count("/") > 3 else ""
        if rest.startswith("contents/") and r.method == "PUT":
            if access != "write":
                return httpx.Response(403, json={})
            if self.conflicts:
                self.conflicts -= 1
                return httpx.Response(409, json={})
            path = rest.removeprefix("contents/")
            self.files[repo, path] = base64.b64decode(body["content"]).decode()
            self.commits.append(body)
            return httpx.Response(201, json={"content": {"html_url": f"https://github.com/{repo}/blob/main/{path}"}})
        if rest.startswith("contents/"):
            path = rest.removeprefix("contents/")
            if path == "main.py":
                return httpx.Response(200, json={"content": base64.b64encode(b"print(1)").decode()})
            return httpx.Response(200, json={"sha": "abc"}) if (repo, path) in self.files else httpx.Response(404, json={})
        if rest.startswith("git/trees/"):
            return httpx.Response(200, json={"tree": [{"type": "blob", "path": "main.py", "size": 8}]})
        return httpx.Response(200, json={"default_branch": "main"})


@pytest.fixture
def gh():
    return FakeGitHub()


@pytest.fixture
def client(tmp_path, gh):
    s = Settings(database_url=f"sqlite:///{tmp_path}/g.db", content_dir=REPO_ROOT / "content", supabase_url=URL, supabase_publishable_key="k",
                 owner_emails=parse_emails(OWNER), github_token="ghp_owner", solutions_repo="me/solutions", github_app_client_id="Iv1.app",
                 github_app_client_secret=SECRET, github_app_private_key=PEM.replace("\n", "\\n"))       # one line, as many hosts store it
    jwks = SimpleNamespace(get_signing_key_from_jwt=lambda t: SimpleNamespace(key=KEY.public_key()))
    c = TestClient(create_app(s, llm_factory=lambda: FakeLLM(FULL), verifier=SupabaseVerifier(URL, jwks),
                              http_client_factory=lambda: httpx.AsyncClient(transport=httpx.MockTransport(gh))))
    c.post("/api/members", json={"email": FRIEND}, headers=auth(OWNER))
    c.headers.update(auth(FRIEND))
    return c


def state_for(c, **kw):
    return parse_qs(urlparse(c.post("/api/github/start", **kw).json()["url"]).query)["state"][0]


def connect(c, code="code-ada", **kw):
    return c.post("/api/github/connect", json={"code": code, "state": state_for(c, **kw)}, **kw)


def test_a_learner_saves_to_their_own_repo_as_themselves(client, gh):
    assert client.get("/api/github").json() == {"available": True, "connected": False}
    assert connect(client).json() == {"login": "ada"}
    assert gh.revoked == ["user-code-ada"]                                    # the sign-in token is thrown away at once
    st = client.get("/api/github").json()
    assert st["installed"] and [r["name"] for r in st["repos"]] == ["ada/solutions", "ada/private-project"] and st["repo"] is None
    assert client.put("/api/github", json={"repo": "ada/solutions"}).json() == {"repo": "ada/solutions", "auto_save": True}
    assert client.get("/api/config").json()["github"] == {"available": True, "repo": "ada/solutions", "auto_save": True}
    client.post(EX + "/attempts", json={"code": "x = 1\n", "passed": True})
    assert client.get("/api/github/pending").json() == [{"module_id": "m0.1", "exercise_id": "e01-vat-prices"}]
    assert client.post(EX + "/sync").json()["repo"] == "ada/solutions"
    assert gh.files == {("ada/solutions", "ai-engineering/m0.1/e01-vat-prices/solution.py"): "x = 1\n"}
    assert gh.commits[0]["author"] == {"name": "ada", "email": "7+ada@users.noreply.github.com"}
    assert list(gh.tokens.values())[-1] == (["ada/solutions"], "write")       # the saving token opens this one repo only
    assert client.get("/api/github/pending").json() == []


def test_each_course_has_its_own_folder(client, gh):
    connect(client)
    client.put("/api/github", json={"repo": "ada/solutions"})
    client.get("/api/github")
    client.put("/api/github", json={"repo": "ada/solutions"})
    client.post("/api/modules/cy01/exercises/e01-open-a-case-folder/attempts", json={"code": "mkdir case\n", "passed": True})
    client.post("/api/modules/cy01/exercises/e01-open-a-case-folder/sync")
    assert [p for _, p in gh.files] == ["ai-cybersecurity/cy01/e01-open-a-case-folder/solution.sh"]


def test_nobody_can_attach_their_github_to_another_profile(client, gh):
    foreign = state_for(client, headers=auth(OWNER))
    r = client.post("/api/github/connect", json={"code": "code-ada", "state": foreign})
    assert r.status_code == 400 and "different account" in r.json()["detail"]
    forged = jwt.encode({"sub": f"id-{FRIEND}", "aud": "github-connect", "exp": 9999999999}, "x" * 40, algorithm="HS256")
    for bad in (forged, "nonsense"):
        assert client.post("/api/github/connect", json={"code": "code-ada", "state": bad}).status_code == 400
    assert connect(client, code="wrong").status_code == 400
    assert client.get("/api/github").json()["connected"] is False


def test_links_are_separate_per_person(client, gh):
    connect(client)
    assert client.get("/api/github", headers=auth(OWNER)).json()["connected"] is False
    assert client.put("/api/github", json={"repo": "ada/solutions"}, headers=auth(OWNER)).status_code == 409


def test_not_installed_yet_then_one_repo_is_chosen_for_you(client, gh):
    connect(client, code="code-bob")
    st = client.get("/api/github").json()
    assert (st["installed"], st["repos"], st["repo_choice_url"]) == (False, [], "https://github.com/apps/learn-app/installations/new")
    client.post(EX + "/attempts", json={"code": "x", "passed": True})
    assert client.post(EX + "/sync").status_code == 409
    gh.installs["bob"] = SimpleNamespace(id=80, account=8, repos=["my-work"], suspended=None)
    assert client.get("/api/github").json()["repo"] == "bob/my-work"


def test_a_reused_login_name_does_not_open_someone_elses_account(client, gh):
    connect(client)
    gh.installs["ada"].account = 999
    assert client.get("/api/github").json()["installed"] is False


def test_only_allowed_repos_can_be_chosen_and_withdrawn_access_is_noticed(client, gh):
    connect(client)
    client.get("/api/github")
    assert client.put("/api/github", json={"repo": "me/solutions"}).status_code == 409
    client.put("/api/github", json={"repo": "ada/solutions"})
    client.post(EX + "/attempts", json={"code": "x", "passed": True})
    gh.installs["ada"].repos = ["private-project", "other"]
    r = client.post(EX + "/sync")
    assert r.status_code == 409 and "Open Settings" in r.json()["detail"]
    assert client.get("/api/github").json()["repo"] is None


def test_another_repo_gets_everything_again(client, gh):
    connect(client)
    client.get("/api/github")
    client.put("/api/github", json={"repo": "ada/solutions"})
    client.post(EX + "/attempts", json={"code": "x", "passed": True})
    client.post(EX + "/sync")
    client.put("/api/github", json={"repo": "ada/private-project", "auto_save": False})
    assert len(client.get("/api/github/pending").json()) == 1
    assert client.get("/api/config").json()["github"]["auto_save"] is False


def test_two_saves_at_once_are_retried(client, gh):
    connect(client)
    client.get("/api/github")
    client.put("/api/github", json={"repo": "ada/solutions"})
    client.post(EX + "/attempts", json={"code": "x", "passed": True})
    gh.conflicts = 1
    assert client.post(EX + "/sync").status_code == 200


def test_disconnect_removes_the_app_and_the_record(client, gh):
    connect(client)
    client.get("/api/github")
    assert client.delete("/api/github").json() == {"ok": True}
    assert "ada" not in gh.installs and client.get("/api/github").json()["connected"] is False


def test_private_projects_can_be_audited_with_read_access_only(client, gh):
    pass_all_exercises(client)
    private = {"repo_url": "https://github.com/ada/private-project"}
    assert client.post("/api/modules/m0.1/submit", json=private).status_code == 404        # not connected: invisible
    connect(client)
    client.get("/api/github")
    assert client.post("/api/modules/m0.1/submit", json=private).status_code == 200
    assert list(gh.tokens.values())[-1] == (["ada/private-project"], "read")


def test_callback_only_forwards_to_our_own_page(client):
    r = client.get("/api/github/callback?code=a/b&state=c.d", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/#/settings/github/a%2Fb/c.d" and unquote("a%2Fb") == "a/b"
    assert client.get("/api/github/callback", follow_redirects=False).headers["location"] == "/#/settings/github"


def test_without_the_app_nothing_changes(make_client):
    c = make_client()
    assert c.get("/api/config").json()["github"] == {"available": False, "repo": None, "auto_save": False}
    assert c.get("/api/github").json() == {"available": False, "connected": False}
    assert c.post("/api/github/start").status_code == 503 and c.get("/api/github/pending").json() == []

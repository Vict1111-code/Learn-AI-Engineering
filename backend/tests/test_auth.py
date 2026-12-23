"""Sign-in, invitations and separation between people. Tokens are really signed; only the key download is faked."""
import time
from types import SimpleNamespace

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient

from app.config import REPO_ROOT, Settings, parse_emails
from app.main import create_app
from app.services.auth import SupabaseVerifier
from conftest import FakeLLM, fake_github, pass_all_exercises

URL = "https://proj.supabase.co"
KEY = ec.generate_private_key(ec.SECP256R1())
OTHER_KEY = ec.generate_private_key(ec.SECP256R1())
OWNER, FRIEND, STRANGER = "owner@example.com", "friend@example.com", "stranger@example.com"
FULL = {"pipeline": 25, "correctness": 25, "transparency": 15, "tests": 15, "structure": 10, "docs": 10}


def token(email, key=KEY, alg="ES256", **over):
    claims = {"sub": f"id-{email}", "email": email, "aud": "authenticated", "iss": f"{URL}/auth/v1",
              "exp": int(time.time()) + 600, "role": "authenticated", **over}
    return jwt.encode({k: v for k, v in claims.items() if v is not None}, key, algorithm=alg)


def auth(email, **kw):
    return {"Authorization": f"Bearer {token(email, **kw)}"}


@pytest.fixture
def client(tmp_path):
    seen = []

    def gh(request):
        seen.append(request.headers.get("authorization"))
        return fake(request)
    fake = fake_github()
    s = Settings(database_url=f"sqlite:///{tmp_path}/a.db", content_dir=REPO_ROOT / "content", api_token="old-shared-token",
                 supabase_url=URL, supabase_publishable_key="sb_publishable_x", owner_emails=parse_emails(" Owner@Example.com "),
                 github_token="ghp_fake", solutions_repo="me/solutions", member_audits_per_day=2)
    jwks = SimpleNamespace(get_signing_key_from_jwt=lambda t: SimpleNamespace(key=KEY.public_key()))
    app = create_app(s, llm_factory=lambda: FakeLLM(FULL), verifier=SupabaseVerifier(URL, jwks),
                     http_client_factory=lambda: httpx.AsyncClient(transport=httpx.MockTransport(gh)))
    c = TestClient(app)
    c.github_auth = seen
    return c


def as_user(client, email):
    client.headers.update(auth(email))
    return client


def test_every_api_route_except_public_ones_needs_sign_in(client):
    public = {"/api/health", "/api/auth/config", "/api/github/callback"}      # the callback only forwards to the page
    checked = 0
    for path, methods in client.get("/openapi.json").json()["paths"].items():
        if path in public:
            continue
        for method in methods:
            concrete = path.replace("{module_id}", "m0.1").replace("{concept_id}", "c01").replace("{ex_id}", "e01-vat-prices").replace("{email}", FRIEND)
            r = client.request(method.upper(), concrete, json={"code": "x", "passed": True, "minutes": 5, "repo_url": "x", "email": FRIEND})
            assert r.status_code == 401, (method, path, r.status_code)
            checked += 1
    assert checked >= 14


def test_auth_config_is_public_and_has_no_secret(client):
    assert client.get("/api/auth/config").json() == {"mode": "supabase", "url": URL, "key": "sb_publishable_x"}


@pytest.mark.parametrize("bad", [
    lambda: token(OWNER, key=OTHER_KEY),
    lambda: token(OWNER, exp=int(time.time()) - 60),
    lambda: token(OWNER, exp=None),
    lambda: token(OWNER, aud="anon"),
    lambda: token(OWNER, iss="https://evil.supabase.co/auth/v1"),
    lambda: jwt.encode({"sub": "x", "email": OWNER}, None, algorithm="none"),
    lambda: "old-shared-token",
    lambda: "garbage",
])
def test_bad_tokens_are_refused(client, bad):
    assert client.get("/api/me", headers={"Authorization": f"Bearer {bad()}"}).status_code == 401


def test_public_key_cannot_be_used_as_a_shared_secret(client):
    import base64
    import hashlib
    import hmac
    import json
    b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=")  # noqa: E731
    pem = KEY.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    body = {"sub": "x", "email": OWNER, "aud": "authenticated", "iss": f"{URL}/auth/v1", "exp": int(time.time()) + 600}
    msg = b64(b'{"alg":"HS256","typ":"JWT"}') + b"." + b64(json.dumps(body).encode())
    forged = (msg + b"." + b64(hmac.new(pem, msg, hashlib.sha256).digest())).decode()
    assert client.get("/api/me", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


def test_owner_is_recognised_whatever_the_case(client):
    me = client.get("/api/me", headers=auth("OWNER@example.com")).json()
    assert me["role"] == "owner" and me["email"] == OWNER


def test_uninvited_people_are_refused_even_with_a_valid_sign_in(client):
    r = client.get("/api/curriculum", headers=auth(STRANGER))
    assert r.status_code == 403 and "not been invited" in r.json()["detail"]


def test_self_edited_metadata_and_anonymous_sessions_do_not_grant_access(client):
    fake = auth(STRANGER, user_metadata={"email": OWNER, "role": "owner"}, app_role="owner")
    assert client.get("/api/me", headers=fake).status_code == 403
    assert client.get("/api/me", headers=auth(None, sub="anon")).status_code == 403
    assert client.get("/api/me", headers=auth(OWNER, is_anonymous=True)).status_code == 403


def test_invite_then_remove_takes_effect_immediately(client):
    assert client.post("/api/members", json={"email": " Friend@Example.com "}, headers=auth(OWNER)).status_code == 422
    assert client.post("/api/members", json={"email": "Friend@Example.com"}, headers=auth(OWNER)).json() == {"email": FRIEND}
    same = auth(FRIEND)
    assert client.get("/api/me", headers=same).json()["role"] == "member"
    assert [m["email"] for m in client.get("/api/members", headers=auth(OWNER)).json()] == [FRIEND]
    assert client.delete(f"/api/members/{FRIEND}", headers=auth(OWNER)).status_code == 200
    assert client.get("/api/me", headers=same).status_code == 403
    assert client.delete(f"/api/members/{FRIEND}", headers=auth(OWNER)).status_code == 404


def test_invite_validation(client):
    assert client.post("/api/members", json={"email": "nope"}, headers=auth(OWNER)).status_code == 422
    assert client.post("/api/members", json={"email": OWNER}, headers=auth(OWNER)).status_code == 409


def test_members_cannot_manage_people_or_use_the_owners_repo(client):
    client.post("/api/members", json={"email": FRIEND}, headers=auth(OWNER))
    h = auth(FRIEND)
    assert client.get("/api/members", headers=h).status_code == 403
    assert client.post("/api/members", json={"email": STRANGER}, headers=h).status_code == 403
    assert client.delete(f"/api/members/{FRIEND}", headers=h).status_code == 403
    client.post("/api/modules/m0.1/exercises/e01-vat-prices/attempts", json={"code": "x", "passed": True}, headers=h)
    assert client.post("/api/modules/m0.1/exercises/e01-vat-prices/sync", headers=h).status_code == 409
    cfg = client.get("/api/config", headers=h).json()
    assert cfg["solutions_repo"] is None and cfg["github_sync_configured"] is False


def test_progress_is_separate_per_person(client):
    client.post("/api/members", json={"email": FRIEND}, headers=auth(OWNER))
    as_user(client, OWNER)
    pass_all_exercises(client)
    concept = client.get("/api/modules/m0.1").json()["concepts"][0]["id"]
    client.post(f"/api/modules/m0.1/concepts/{concept}/read")
    client.post("/api/study-log", json={"minutes": 45, "note": "mine"})
    assert client.post("/api/modules/m0.1/submit", json={"repo_url": "https://github.com/me/proj"}).json()["passed"] is True
    assert client.get("/api/modules/m0.2").status_code == 200

    as_user(client, FRIEND)
    assert client.get("/api/modules/m0.2").status_code == 423
    mod = client.get("/api/modules/m0.1").json()
    assert not any(e["passed"] or e["failed_attempts"] for e in mod["exercises"])
    assert mod["concepts_read"] == [] and mod["best_score"] is None and mod["passed"] is False
    assert client.get("/api/modules/m0.1/submissions").json() == [] and client.get("/api/study-log").json() == []
    assert client.get("/api/modules/m0.1/exercises/e01-vat-prices/solution").status_code == 403
    d = client.get("/api/dashboard").json()
    assert (d["xp"], d["minutes_total"], d["streak_days"], d["units_passed"]) == (0, 0, 0, 0)
    assert all(m["best_score"] is None and m["exercises_passed"] == 0 for p in client.get("/api/curriculum").json()["phases"] for m in p["modules"])
    # both people can mark the same concept
    assert client.post(f"/api/modules/m0.1/concepts/{concept}/read").status_code == 200


def test_member_audits_never_use_the_owners_github_token_and_are_limited(client):
    client.post("/api/members", json={"email": FRIEND}, headers=auth(OWNER))
    as_user(client, FRIEND)
    pass_all_exercises(client)
    go = lambda: client.post("/api/modules/m0.1/submit", json={"repo_url": "https://github.com/me/proj"}).status_code  # noqa: E731
    client.github_auth.clear()
    assert go() == 200 and client.github_auth and not any(client.github_auth)
    assert go() == 200 and go() == 429
    as_user(client, OWNER)
    pass_all_exercises(client)
    client.github_auth.clear()
    assert go() == 200 and all(client.github_auth)


def test_hosted_server_without_sign_in_configured_stays_closed(tmp_path):
    s = Settings(database_url=f"sqlite:///{tmp_path}/h.db", content_dir=REPO_ROOT / "content", api_token=None, supabase_url=None, hosted=True)
    assert TestClient(create_app(s)).get("/api/curriculum").status_code == 503

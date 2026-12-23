"""Each learner connects their own GitHub account, through a GitHub App.

1. The learner signs in on GitHub once, which proves which GitHub account is theirs. That token is used for one call and revoked.
2. The learner installs the app and picks the repositories it may use. GitHub keeps that choice, and can end it at any time.
3. When a solution is saved, the server makes a token for that one repository. It lasts an hour at most and is never stored.

The database holds only a GitHub user id, a login name, an installation id and a repo name: nothing that could be stolen and used.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from urllib.parse import quote, urlencode

import httpx
import jwt

from .github_sync import API, SyncError, _headers

WEB = "https://github.com"
_AUD = "github-connect"


@dataclass(frozen=True)
class Installation:
    id: int
    repo_choice_url: str


class GitHubApp:
    def __init__(self, client_id: str, client_secret: str, private_key: str, callback_url: str | None = None):
        self.client_id, self._secret, self.callback_url = client_id, client_secret, callback_url
        self._key = private_key.replace("\\n", "\n").strip() + "\n"       # hosts often store the key on one line
        self._slug: str | None = None

    # ---- step 1: whose account is it? ----------------------------------
    def authorize_url(self, user_id: str) -> str:
        """`state` names the signed-in learner, so nobody can attach their own GitHub account to someone else's profile, or the reverse."""
        state = jwt.encode({"sub": user_id, "aud": _AUD, "exp": int(time.time()) + 600}, self._secret, algorithm="HS256")
        q = {"client_id": self.client_id, "state": state, "allow_signup": "true"}
        if self.callback_url:
            q["redirect_uri"] = self.callback_url
        return f"{WEB}/login/oauth/authorize?{urlencode(q)}"

    def check_state(self, state: str, user_id: str) -> None:
        try:
            sub = jwt.decode(state, self._secret, algorithms=["HS256"], audience=_AUD, options={"require": ["exp", "sub", "aud"]})["sub"]
        except jwt.PyJWTError as e:
            raise SyncError("That GitHub link has expired. Press Connect GitHub again.", 400) from e
        if sub != user_id:
            raise SyncError("That GitHub link was started by a different account. Press Connect GitHub again.", 400)

    async def identify(self, client: httpx.AsyncClient, code: str) -> tuple[int, str]:
        r = await self._call(client, "POST", f"{WEB}/login/oauth/access_token", headers={"Accept": "application/json"},
                             json={"client_id": self.client_id, "client_secret": self._secret, "code": code})
        token = r.json().get("access_token") if r.status_code == 200 else None      # GitHub answers 200 with an error inside
        if not token:
            raise SyncError("GitHub did not accept that sign-in. Press Connect GitHub again.", 400)
        try:
            me = await self._call(client, "GET", f"{API}/user", headers=_headers(token))
            if me.status_code != 200:
                raise SyncError(f"GitHub returned {me.status_code} while reading your account name.")
            return int(me.json()["id"]), str(me.json()["login"])
        finally:
            try:
                await client.request("DELETE", f"{API}/applications/{self.client_id}/token", auth=(self.client_id, self._secret),
                                     headers={"Accept": "application/vnd.github+json"}, json={"access_token": token})
            except httpx.HTTPError:
                pass                                                     # it expires by itself

    # ---- step 2: what may the platform use? ----------------------------
    def _jwt(self) -> dict:
        now = int(time.time())
        try:
            return _headers(jwt.encode({"iat": now - 60, "exp": now + 540, "iss": self.client_id}, self._key, algorithm="RS256"))
        except (ValueError, jwt.PyJWTError) as e:
            raise SyncError("GITHUB_APP_PRIVATE_KEY is not a valid key. Paste the whole .pem file, including its first and last line.", 503) from e

    async def slug(self, client: httpx.AsyncClient) -> str:
        if self._slug is None:
            r = await self._call(client, "GET", f"{API}/app", headers=self._jwt())
            if r.status_code != 200:
                raise SyncError(f"GitHub does not recognise this platform's GitHub App ({r.status_code}). The owner should check the GITHUB_APP_ settings.", 503)
            self._slug = str(r.json()["slug"])
        return self._slug

    async def install_url(self, client: httpx.AsyncClient) -> str:
        return f"{WEB}/apps/{quote(await self.slug(client))}/installations/new"

    async def find_installation(self, client: httpx.AsyncClient, github_id: int, login: str) -> Installation | None:
        """Asked of GitHub with the app's own key. An installation id from a web address is never trusted."""
        r = await self._call(client, "GET", f"{API}/users/{quote(login)}/installation", headers=self._jwt())
        if r.status_code == 404:
            return None
        if r.status_code != 200:
            raise SyncError(f"GitHub returned {r.status_code} while looking for the app in your account.")
        j = r.json()
        if j.get("suspended_at") or int(j["account"]["id"]) != github_id:       # a login name can be given up and taken by someone else
            return None
        return Installation(int(j["id"]), str(j["html_url"]))

    async def token(self, client: httpx.AsyncClient, installation_id: int, *, repo: str | None = None, access: str = "read") -> str | None:
        """A short-lived token, limited to one repository when `repo` is given. None: the learner has not allowed it."""
        body: dict = {"permissions": {"contents": access, "metadata": "read"}}
        if repo:
            body["repositories"] = [repo]
        r = await self._call(client, "POST", f"{API}/app/installations/{installation_id}/access_tokens", headers=self._jwt(), json=body)
        if r.status_code in (403, 404, 422):
            return None
        if r.status_code != 201:
            raise SyncError(f"GitHub returned {r.status_code} while opening your repository.")
        return str(r.json()["token"])

    async def repos(self, client: httpx.AsyncClient, installation_id: int) -> list[dict]:
        token = await self.token(client, installation_id)
        if token is None:
            return []
        r = await self._call(client, "GET", f"{API}/installation/repositories?per_page=100", headers=_headers(token))
        if r.status_code != 200:
            raise SyncError(f"GitHub returned {r.status_code} while listing your repositories.")
        return [{"name": x["full_name"], "private": bool(x["private"])} for x in r.json()["repositories"] if not x.get("archived")]

    async def uninstall(self, client: httpx.AsyncClient, installation_id: int) -> None:
        r = await self._call(client, "DELETE", f"{API}/app/installations/{installation_id}", headers=self._jwt())
        if r.status_code not in (204, 404):
            raise SyncError(f"GitHub returned {r.status_code} while disconnecting. Try again, or remove the app in your GitHub settings.")

    @staticmethod
    async def _call(client: httpx.AsyncClient, method: str, url: str, **kw) -> httpx.Response:
        try:
            return await client.request(method, url, **kw)
        except httpx.HTTPError as e:
            raise SyncError(f"Network error talking to GitHub: {e.__class__.__name__}") from e

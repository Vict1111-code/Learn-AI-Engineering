"""Push exercise solutions to the learner's own solutions repo via the GitHub contents API."""
from __future__ import annotations

import base64
import re

import httpx

API = "https://api.github.com"
_SAFE = re.compile(r"^[A-Za-z0-9._-]+$")


class SyncError(Exception):
    def __init__(self, message: str, status: int = 502):
        super().__init__(message)
        self.status = status


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "learn-ai-engineering"}


def solution_path(module_id: str, exercise_id: str, filename: str = "solution.py") -> str:
    for part in (module_id, exercise_id, filename):
        if not _SAFE.match(part) or part in {".", ".."}:
            raise SyncError("invalid path component", 400)
    return f"{module_id}/{exercise_id}/{filename}"


async def push_solution(*, token: str | None, repo: str | None, module_id: str, exercise_id: str,
                        code: str, client: httpx.AsyncClient | None = None, filename: str = "solution.py") -> dict:
    if not token or not repo:
        raise SyncError("GitHub sync is not configured. Set GITHUB_TOKEN and SOLUTIONS_REPO (owner/repo).", 503)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise SyncError("SOLUTIONS_REPO must look like owner/repo", 500)
    path = solution_path(module_id, exercise_id, filename)
    url = f"{API}/repos/{repo}/contents/{path}"
    own = client is None
    client = client or httpx.AsyncClient(timeout=20)
    try:
        existing = await client.get(url, headers=_headers(token))
        sha = existing.json().get("sha") if existing.status_code == 200 else None
        if existing.status_code not in (200, 404):
            raise SyncError(f"GitHub returned {existing.status_code} while reading {path}")
        body = {"message": f"solve {module_id}/{exercise_id}", "content": base64.b64encode(code.encode()).decode()}
        if sha:
            body["sha"] = sha
        put = await client.put(url, headers=_headers(token), json=body)
        if put.status_code not in (200, 201):
            raise SyncError(f"GitHub returned {put.status_code} while writing {path}")
        return {"path": path, "repo": repo, "created": sha is None,
                "url": put.json().get("content", {}).get("html_url")}
    except httpx.HTTPError as e:
        raise SyncError(f"Network error talking to GitHub: {e.__class__.__name__}") from e
    finally:
        if own:
            await client.aclose()

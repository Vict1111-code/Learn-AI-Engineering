from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def parse_emails(raw: str) -> frozenset[str]:
    return frozenset(e.strip().lower() for e in raw.split(",") if e.strip())


def clean_env(environ=os.environ) -> None:
    """Remove spaces and line breaks around our settings. A key pasted into a dashboard often brings a line break along,
    and an HTTP header that contains one is refused before the request leaves the server."""
    for name in ("DATABASE_URL", "PLATFORM_API_TOKEN", "SUPABASE_URL", "SUPABASE_PUBLISHABLE_KEY", "GITHUB_TOKEN", "SOLUTIONS_REPO",
                 "GITHUB_APP_CLIENT_ID", "GITHUB_APP_CLIENT_SECRET", "GITHUB_APP_CALLBACK_URL",
                 "OPENAI_API_KEY", "OPENAI_MODEL", "ANTHROPIC_API_KEY", "ANTHROPIC_MODEL"):
        if name in environ and environ[name] != environ[name].strip():
            environ[name] = environ[name].strip()


def default_database_url() -> str:
    # Serverless filesystems are read-only except /tmp, and /tmp is not shared between instances:
    # set DATABASE_URL (Postgres) for progress that survives. SQLite in /tmp is only a demo fallback.
    return "sqlite:////tmp/platform.db" if os.environ.get("VERCEL") else "sqlite:///./platform.db"


@dataclass
class Settings:
    database_url: str = field(default_factory=lambda: os.environ.get("DATABASE_URL") or default_database_url())
    content_dir: Path = field(default_factory=lambda: Path(os.environ.get("CONTENT_DIR", REPO_ROOT / "content")))
    api_token: str | None = field(default_factory=lambda: os.environ.get("PLATFORM_API_TOKEN") or None)
    supabase_url: str | None = field(default_factory=lambda: (os.environ.get("SUPABASE_URL") or "").rstrip("/") or None)
    supabase_publishable_key: str | None = field(default_factory=lambda: os.environ.get("SUPABASE_PUBLISHABLE_KEY") or None)
    owner_emails: frozenset[str] = field(default_factory=lambda: parse_emails(os.environ.get("OWNER_EMAILS", "")))
    member_audits_per_day: int = field(default_factory=lambda: int(os.environ.get("MEMBER_AUDITS_PER_DAY") or 5))
    hosted: bool = field(default_factory=lambda: bool(os.environ.get("VERCEL")))
    pass_mark: int = 80
    github_token: str | None = field(default_factory=lambda: os.environ.get("GITHUB_TOKEN") or None)
    solutions_repo: str | None = field(default_factory=lambda: os.environ.get("SOLUTIONS_REPO") or None)  # "owner/repo"
    # A GitHub App lets every learner save to their own account. See docs/GITHUB_APP.md.
    github_app_client_id: str | None = field(default_factory=lambda: os.environ.get("GITHUB_APP_CLIENT_ID") or None)
    github_app_client_secret: str | None = field(default_factory=lambda: os.environ.get("GITHUB_APP_CLIENT_SECRET") or None)
    github_app_private_key: str | None = field(default_factory=lambda: os.environ.get("GITHUB_APP_PRIVATE_KEY") or None)
    github_app_callback_url: str | None = field(default_factory=lambda: os.environ.get("GITHUB_APP_CALLBACK_URL") or None)
    openai_api_key: str | None = field(default_factory=lambda: os.environ.get("OPENAI_API_KEY") or None)
    openai_model: str = field(default_factory=lambda: os.environ.get("OPENAI_MODEL", "gpt-6-luna"))
    anthropic_api_key: str | None = field(default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY") or None)
    anthropic_model: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5"))
    cors_origins: list[str] = field(default_factory=lambda: os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(","))
    solution_reveal_after_failures: int = 2

    def __new__(cls, *args, **kwargs):
        clean_env()              # before the field defaults read the environment
        return super().__new__(cls)

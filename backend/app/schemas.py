from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class AttemptIn(BaseModel):
    code: str = Field(max_length=50_000)
    passed: bool
    tests_passed: int = Field(ge=0, le=1000, default=0)
    tests_total: int = Field(ge=0, le=1000, default=0)


class StudyLogIn(BaseModel):
    day: date | None = None
    minutes: int = Field(gt=0, le=1440)
    module_id: str | None = Field(default=None, max_length=32)
    note: str = Field(default="", max_length=500)


class SubmitIn(BaseModel):
    repo_url: str = Field(max_length=300)


class GitHubConnectIn(BaseModel):
    code: str = Field(min_length=1, max_length=200)
    state: str = Field(min_length=1, max_length=1000)


class GitHubSettingsIn(BaseModel):
    repo: str | None = Field(default=None, max_length=200)
    auto_save: bool | None = None


class InviteIn(BaseModel):
    email: str = Field(min_length=3, max_length=320, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

"""When the AI service fails, the learner gets a clear message and the key stays out of errors and logs."""
import asyncio
import logging
import traceback

import httpx
import pytest
from app.config import Settings
from app.services.audit import AnthropicLLM, AuditError, OpenAILLM

KEY = "sk-test-SECRETVALUE"


def failing(llm, status=None, code=None):
    """Points the SDK at a server that always fails, or at no server at all."""
    import anthropic
    import openai

    def handler(request):
        if status is None:
            raise httpx.ConnectError(f"no route, header was Bearer {KEY}")
        return httpx.Response(status, json={"error": {"message": f"bad key {KEY}", "code": code, "type": code}})

    mod = openai if isinstance(llm, OpenAILLM) else anthropic
    make = openai.AsyncOpenAI if isinstance(llm, OpenAILLM) else anthropic.AsyncAnthropic
    client = mod.DefaultAsyncHttpxClient(transport=_transport(mod, handler))
    llm._client = make(api_key=KEY, http_client=client, max_retries=0)
    return llm


def _transport(mod, handler):
    # Newer SDKs ship their own copy of httpx; build the mock from the same package as their client.
    import importlib
    base = next(c for c in mod.DefaultAsyncHttpxClient.__mro__ if c.__name__ == "AsyncClient")
    lib = importlib.import_module(base.__module__.split(".")[0])

    def wrapped(request):
        try:
            r = handler(request)
        except httpx.ConnectError as e:
            raise lib.ConnectError(str(e)) from None
        return lib.Response(r.status_code, content=r.content, headers={"content-type": "application/json"})
    return lib.MockTransport(wrapped)


@pytest.mark.parametrize("make", [OpenAILLM, AnthropicLLM])
@pytest.mark.parametrize("status, code, words", [
    (401, "invalid_api_key", "key on the server was rejected"),
    (404, "model_not_found", "model set on the server is not available"),
    (429, "rate_limit_exceeded", "too many requests"),
    (500, None, "could not be reached"),
    (None, None, "could not be reached"),
])
def test_clear_message_without_the_key(make, status, code, words, caplog):
    caplog.set_level(logging.DEBUG, logger="app")
    with pytest.raises(AuditError) as e:
        asyncio.run(failing(make(KEY, "m"), status, code).complete("s", "u"))
    assert words in str(e.value) and "not counted" in str(e.value) and e.value.status == 502
    shown = "".join(traceback.format_exception(e.value)) + "".join(r.getMessage() for r in caplog.records if r.name.startswith("app"))
    assert "SECRETVALUE" not in shown


@pytest.mark.parametrize("code, words", [
    ("credit_balance_exhausted", "no credit left"), ("insufficient_quota", "no credit left"),
    ("organization_spend_limit_exceeded", "spending limit"), ("project_spend_limit_exceeded", "spending limit"),
    ("api_key_spend_limit_exceeded", "spending limit"), ("organization_usage_limit_exceeded", "spending limit"),
    ("slow_down", "too many requests"),
])
def test_billing_problems_are_not_reported_as_a_busy_service(code, words):
    with pytest.raises(AuditError, match=words):
        asyncio.run(failing(OpenAILLM(KEY, "m"), 429, code).complete("s", "u"))


def test_settings_ignore_line_breaks_around_values(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", f" {KEY}\n")
    monkeypatch.setenv("OPENAI_MODEL", "some-model\r\n")
    monkeypatch.setenv("GITHUB_TOKEN", "\n")
    s = Settings()
    assert s.openai_api_key == KEY and s.openai_model == "some-model" and s.github_token is None

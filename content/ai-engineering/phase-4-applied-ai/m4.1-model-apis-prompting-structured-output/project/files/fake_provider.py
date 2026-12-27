"""A fake model provider for tests. It never touches the network and costs nothing.

Script what it should do, call it like a provider, then check what your code sent and how it handled each answer:

    fake = FakeProvider([
        FakeError(429, retry_after=1.0),
        FakeReply('{"category": "billing", "urgency": 4}', input_tokens=120, output_tokens=18),
    ])
    reply = fake.complete(system="...", messages=[{"role": "user", "content": "..."}], max_output=200)
    assert len(fake.requests) == 1
"""
from dataclasses import dataclass, field


class FakeError(Exception):
    def __init__(self, status, retry_after=None):
        super().__init__(f"fake API error {status}")
        self.status, self.retry_after = status, retry_after


@dataclass
class FakeReply:
    text: str
    input_tokens: int = 100
    output_tokens: int = 20
    cache_read_tokens: int = 0
    stop_reason: str = "end_turn"          # or "max_tokens", "refusal"
    model: str = "fake-model-1"
    request_id: str = field(default="req_fake")


class FakeProvider:
    name = "fake"

    def __init__(self, script):
        self.script, self.requests = list(script), []

    def complete(self, *, system, messages, max_output, model="fake-model-1", **options):
        self.requests.append({"system": system, "messages": [dict(m) for m in messages], "max_output": max_output, "model": model, **options})
        if not self.script:
            raise AssertionError("the fake provider ran out of scripted answers: your code made more calls than the test expected")
        step = self.script.pop(0)
        if isinstance(step, Exception):
            raise step
        return step

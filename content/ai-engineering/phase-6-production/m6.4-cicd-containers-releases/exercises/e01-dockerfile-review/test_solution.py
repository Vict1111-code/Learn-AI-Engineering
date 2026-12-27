from solution import instructions, review

GOOD = """
# a good one
FROM python:3.12.8-slim-bookworm
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir \\
    -r requirements.txt
COPY . .
USER 10001
HEALTHCHECK CMD python -c "print('ok')"
CMD ["python", "server.py"]
"""

BAD = """
FROM python
ENV OPENAI_API_KEY=sk-not-a-real-key
COPY . .
RUN pip install -r requirements.txt
CMD python server.py
"""


def test_instructions():
    ins = instructions(GOOD)
    assert ins[0] == ("FROM", "python:3.12.8-slim-bookworm")
    assert ins[3] == ("RUN", "pip install --no-cache-dir -r requirements.txt")
    assert len(ins) == 8
    assert instructions("from alpine:3.20\n  # note\nrun echo hi") == [("FROM", "alpine:3.20"), ("RUN", "echo hi")]


def test_good_and_bad():
    assert review(GOOD) == []
    assert review(BAD) == ["unpinned-base", "runs-as-root", "cache-busting-copy", "secret-in-image",
                           "no-healthcheck", "shell-form-cmd"]


def test_details():
    base = 'FROM {}\nCOPY requirements.txt .\nRUN pip install -r requirements.txt\nCOPY . .\nUSER app\nHEALTHCHECK CMD true\nCMD ["x"]\n'
    assert review(base.format("python:latest")) == ["unpinned-base"]
    assert review(base.format("python@sha256:" + "a" * 64)) == []
    assert review(base.format("registry.example.com:5000/team/app")) == ["unpinned-base"]
    assert review(base.format("python:3.12").replace("USER app", "USER root")) == ["runs-as-root"]
    assert review(base.format("python:3.12").replace("COPY . .\n", "") + "ARG github_token\n") == ["secret-in-image"]
    assert review(base.format("python:3.12").replace('CMD ["x"]', 'ENTRYPOINT ["x"]')) == []

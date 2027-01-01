from solution import rebuild_seconds, rebuilt, sources, steps, touches

QUICK = """# the quick way
FROM python:3.12.8-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
USER 10001
CMD ["python", "server.py"]
"""

CAREFUL = """FROM python:3.12.8-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY --chown=10001 app/ ./app/
COPY prompts prompts
USER 10001
CMD ["python", "app/server.py"]
"""


def test_steps_skip_comments_and_blanks():
    s = steps(QUICK)
    assert s[0] == ("FROM", "python:3.12.8-slim")
    assert len(s) == 6
    assert steps("  run   pip install x  \n") == [("RUN", "pip install x")]
    assert len(steps(CAREFUL)) == 8


def test_sources_drop_destination_and_options():
    assert sources("requirements.txt .") == ["requirements.txt"]
    assert sources("--chown=10001 app/ ./app/") == ["app/"]
    assert sources("a.txt b.txt /dest/") == ["a.txt", "b.txt"]


def test_touches():
    assert touches(".", "README.md")
    assert touches("app/", "app/server.py")
    assert touches("app", "app/routes/refund.py")
    assert not touches("app", "apple.txt")
    assert touches("requirements.txt", "requirements.txt")
    assert not touches("requirements.txt", "app/server.py")


def test_quick_order_reinstalls_for_any_change():
    assert rebuilt(QUICK, {"README.md"}) == [3, 4, 5, 6]
    assert rebuilt(QUICK, set()) == []


def test_careful_order_keeps_the_install():
    assert rebuilt(CAREFUL, {"app/server.py"}) == [5, 6, 7, 8]
    assert rebuilt(CAREFUL, {"prompts/refund-v8.txt"}) == [6, 7, 8]
    assert rebuilt(CAREFUL, {"requirements.txt"}) == [3, 4, 5, 6, 7, 8]
    assert rebuilt(CAREFUL, {"README.md", "tests/data.csv"}) == []


def test_seconds():
    quick = [5, 0.1, 2, 180, 0.1, 0.1]
    careful = [5, 0.1, 0.2, 180, 1.5, 0.3, 0.1, 0.1]
    assert rebuild_seconds(QUICK, {"app/server.py"}, quick) == 182.2
    assert rebuild_seconds(CAREFUL, {"app/server.py"}, careful) == 2.0
    assert rebuild_seconds(CAREFUL, set(), careful) == 0

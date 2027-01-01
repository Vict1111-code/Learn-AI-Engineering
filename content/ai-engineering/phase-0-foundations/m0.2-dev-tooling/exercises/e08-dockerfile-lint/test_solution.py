from solution import lint_dockerfile

GOOD = """# the pricing service
FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://example.com/pricing"
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
USER nobody
CMD ["python", "-m", "pricing"]
"""

BAD = """FROM python
ENV API_KEY=sk-test-not-a-real-key DEBUG=1
WORKDIR /app
COPY . .
RUN pip install \\
    -r requirements.txt
CMD ["python", "app.py"]
"""


def test_a_good_file_is_clean():
    assert lint_dockerfile(GOOD) == []


def test_the_four_classic_mistakes_and_no_label():
    assert lint_dockerfile(BAD) == [
        (0, "add-labels"), (1, "no-root"), (1, "pin-base-image"),
        (2, "secret-in-image"), (4, "copy-before-install")]


def test_tags_latest_and_digests():
    base = "LABEL a=b\nUSER app\n"
    assert lint_dockerfile("FROM python:latest\n" + base) == [(1, "pin-base-image")]
    assert lint_dockerfile("FROM ghcr.io/org/tool:1.4\n" + base) == []
    assert lint_dockerfile("FROM localhost:5000/tool\n" + base) == [(1, "pin-base-image")]
    assert lint_dockerfile("from python@sha256:" + "a" * 64 + "\n" + base) == []


def test_multi_stage_build():
    text = """FROM python:3.12 AS build
RUN pip install build
COPY . .
RUN python -m build
FROM python:3.12-slim
LABEL app=pricing
COPY --from=build /dist /dist
RUN pip install /dist/*.whl
USER 10001
"""
    # COPY . . comes after the pip install in the first stage, and the last stage has a user
    assert lint_dockerfile(text) == []


def test_root_user_and_user_in_an_earlier_stage_only():
    text = "FROM python:3.12 AS base\nUSER app\nFROM base\nLABEL a=b\nUSER root\n"
    assert lint_dockerfile(text) == [(3, "no-root")]


def test_secret_forms():
    text = ("FROM python:3.12-slim\nLABEL a=b\nUSER app\n"
            "ENV DB_PASSWORD hunter22\nARG GITHUB_TOKEN\nARG build_secret=abc\nENV PORT=8000\n")
    assert lint_dockerfile(text) == [(4, "secret-in-image"), (6, "secret-in-image")]


def test_comments_blank_lines_and_continuations_keep_line_numbers():
    text = "\n# comment\nFROM python:3.12-slim\n\nLABEL a=b\nCOPY \\\n  . .\nRUN pip install -r requirements.txt\nUSER app\n"
    assert lint_dockerfile(text) == [(6, "copy-before-install")]

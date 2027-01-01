from solution import audit, has_default_permissions, kind, problem, uses

SHA = "11bd71901bbe5b1630ceea73d27597364c9af683"

WORKFLOW = f"""name: deploy
on: [push]
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4   # GitHub's own, a tag is allowed
      - uses: "docker/login-action@v3"
      - uses: aquasecurity/trivy-action@{SHA} # 0.28.0
      - uses: some-org/setup-tool@main
      - uses: ./.github/actions/smoke
      - uses: docker://alpine:3.20
      - name: no version
        uses: some-org/lint
"""


def test_uses_finds_every_ref():
    found = uses(WORKFLOW)
    assert [n for n, _ in found] == [9, 10, 11, 12, 13, 14, 16]
    assert found[0] == (9, "actions/checkout@v4")
    assert found[1] == (10, "docker/login-action@v3")
    assert found[2] == (11, f"aquasecurity/trivy-action@{SHA}")


def test_kind():
    assert kind(SHA) == "sha"
    assert kind("v4") == "tag" and kind("4.1.7") == "tag" and kind("v1.2") == "tag"
    assert kind("main") == "branch" and kind("release/v2") == "branch"
    assert kind(SHA[:7]) == "branch"          # a short SHA is not a pin
    assert kind(SHA.upper()) != "sha"


def test_problem_rules():
    assert problem("actions/checkout@v4") is None
    assert problem("github/codeql-action/init@v3") is None
    assert problem("actions/checkout@main") == "branch"
    assert problem("docker/login-action@v3") == "tag-on-third-party"
    assert problem(f"docker/login-action@{SHA}") is None
    assert problem("some-org/lint") == "no-version"
    assert problem("./local") is None
    assert problem("docker://alpine:3.20") == "unpinned-docker"
    assert problem("docker://alpine@sha256:" + "a" * 64) is None


def test_trusted_can_be_changed():
    assert problem("actions/checkout@v4", trusted=()) == "tag-on-third-party"
    assert problem("docker/login-action@v3", trusted=("actions", "docker")) is None


def test_audit():
    assert audit(WORKFLOW) == [
        (10, "docker/login-action@v3", "tag-on-third-party"),
        (12, "some-org/setup-tool@main", "branch"),
        (14, "docker://alpine:3.20", "unpinned-docker"),
        (16, "some-org/lint", "no-version"),
    ]
    assert audit("jobs:\n  a:\n    steps:\n      - run: echo hi\n") == []


def test_default_permissions():
    assert has_default_permissions(WORKFLOW)
    assert not has_default_permissions("jobs:\n  build:\n    permissions:\n      contents: read\n")

from solution import bump, image_tag, level_for, next_version


def test_bump():
    assert bump("1.4.2", "patch") == "1.4.3"
    assert bump("1.4.2", "minor") == "1.5.0"
    assert bump("1.4.2", "major") == "2.0.0"
    assert bump("0.9.9", "patch") == "0.9.10"


def test_level_for():
    assert level_for("fix: retry the model call on 429") == "patch"
    assert level_for("perf(cache): hash keys once") == "patch"
    assert level_for("feat(search): hybrid retrieval") == "minor"
    assert level_for("feat!: drop the v1 API") == "major"
    assert level_for("fix(api)!: rename the reply field") == "major"
    assert level_for("refactor: split app.py\n\nBREAKING CHANGE: config keys renamed") == "major"
    assert level_for("docs: update README") is None
    assert level_for("Fixed the thing") is None
    assert level_for("feature: not a known type") is None


def test_next_version():
    msgs = ["docs: typo", "fix: timeout", "feat: streaming replies", "chore: bump deps"]
    assert next_version("2.3.1", msgs) == "2.4.0"
    assert next_version("2.3.1", ["docs: typo", "test: more cases"]) == "2.3.1"
    assert next_version("2.3.1", ["fix: a", "feat!: b"]) == "3.0.0"
    assert next_version("2.3.1", []) == "2.3.1"


def test_image_tag():
    assert image_tag("2.4.0", "9f2c1d9322de5416da148e18") == "v2.4.0-9f2c1d9"

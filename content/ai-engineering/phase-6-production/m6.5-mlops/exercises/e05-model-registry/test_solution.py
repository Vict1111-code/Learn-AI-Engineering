import pytest

from solution import Registry


def three_versions():
    r = Registry()
    for i in range(3):
        r.register("router", f"run-00{i + 1}", {"golden": 0.80 + i / 100})
    return r


def test_register_counts_per_name():
    r = Registry()
    assert r.register("router", "run-001", {"golden": 0.8}) == 1
    assert r.register("router", "run-002", {"golden": 0.81}) == 2
    assert r.register("triage", "run-003", {"f1": 0.7}) == 1
    assert r.stage("router", 2) == "none"
    assert r.production("router") is None


def test_info_is_a_copy():
    r = Registry()
    m = {"golden": 0.8}
    r.register("router", "run-001", m)
    m["golden"] = 0.99
    info = r.info("router", 1)
    assert info == {"version": 1, "run_id": "run-001", "metrics": {"golden": 0.8}, "stage": "none"}
    info["metrics"]["golden"] = 0.5
    assert r.info("router", 1)["metrics"]["golden"] == 0.8


def test_one_production_version():
    r = three_versions()
    r.promote("router", 1, "production")
    r.promote("router", 2, "staging")
    r.promote("router", 2, "production")
    assert r.production("router") == 2
    assert r.stage("router", 1) == "archived"
    assert r.history("router") == [(1, "none", "production"), (2, "none", "staging"),
                                   (1, "production", "archived"), (2, "staging", "production")]
    r.promote("router", 2, "production")
    assert len(r.history("router")) == 4


def test_bad_stage_and_unknown_version():
    r = three_versions()
    with pytest.raises(ValueError):
        r.promote("router", 1, "prod")
    with pytest.raises(KeyError):
        r.promote("router", 9, "staging")
    with pytest.raises(KeyError):
        r.stage("nobody", 1)


def test_rollback_goes_to_the_previous_production():
    r = three_versions()
    r.promote("router", 1, "production")
    r.promote("router", 2, "production")
    r.promote("router", 3, "production")
    assert r.rollback("router") == 2
    assert r.production("router") == 2
    assert r.stage("router", 3) == "archived"


def test_rollback_ignores_versions_that_never_served():
    r = three_versions()
    r.promote("router", 1, "production")
    r.promote("router", 2, "archived")
    with pytest.raises(ValueError):
        r.rollback("router")
    r.promote("router", 3, "production")
    assert r.rollback("router") == 1

import pytest

from solution import critical_path, downstream, run, stages

PIPE = {
    "lint": [], "test": [], "eval-gate": ["test"], "build": ["lint", "test"],
    "deploy-staging": ["build", "eval-gate"], "smoke": ["deploy-staging"], "deploy-production": ["smoke"],
}


def test_stages():
    assert stages(PIPE) == [["lint", "test"], ["build", "eval-gate"], ["deploy-staging"], ["smoke"],
                            ["deploy-production"]]
    with pytest.raises(ValueError):
        stages({"a": ["b"], "b": ["a"]})
    with pytest.raises(ValueError):
        stages({"a": ["ghost"]})


def test_downstream():
    assert downstream(PIPE, "eval-gate") == ["deploy-production", "deploy-staging", "smoke"]
    assert downstream(PIPE, "test") == ["build", "deploy-production", "deploy-staging", "eval-gate", "smoke"]
    assert downstream(PIPE, "deploy-production") == []


def test_run():
    r = run(PIPE, {"eval-gate": "failure"})
    assert r["build"] == "success" and r["eval-gate"] == "failure"
    assert r["deploy-staging"] == r["smoke"] == r["deploy-production"] == "skipped"
    assert set(run(PIPE, {}).values()) == {"success"}
    unsafe = dict(PIPE, **{"deploy-staging": ["build"]})          # forgot the eval gate
    assert run(unsafe, {"eval-gate": "failure"})["deploy-production"] == "success"


def test_critical_path():
    minutes = {"lint": 1, "test": 6, "eval-gate": 12, "build": 4, "deploy-staging": 3, "smoke": 1.5,
               "deploy-production": 5}
    assert critical_path(PIPE, minutes) == 27.5

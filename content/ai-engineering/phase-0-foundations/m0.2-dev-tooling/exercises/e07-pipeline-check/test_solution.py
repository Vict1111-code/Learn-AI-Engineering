import copy

import pytest
from solution import check_workflow, job_order

GOOD = {
    "on": ["push", "pull_request"],
    "jobs": {
        "build": {"steps": [{"run": "pip install -r requirements.txt"}]},
        "test": {"needs": ["build"], "steps": [{"name": "unit", "run": "pytest -q"}]},
        "scan": {"needs": ["build"], "steps": [{"run": "python scripts/scan_secrets.py ."}]},
        "deploy": {"needs": ["test", "scan"], "if": "github.ref == 'refs/heads/main'",
                   "env": {"API_TOKEN": "${{ secrets.API_TOKEN }}", "REGION": "eu-west-1"},
                   "steps": [{"run": "./deploy.sh"}]},
    },
}


def wf():
    return copy.deepcopy(GOOD)


def test_a_safe_workflow():
    assert check_workflow(wf()) == []


def test_job_order_respects_needs_and_breaks_ties_alphabetically():
    assert job_order(wf()) == ["build", "scan", "test", "deploy"]


def test_job_order_refuses_broken_graphs():
    w = wf()
    w["jobs"]["build"]["needs"] = ["deploy"]
    with pytest.raises(ValueError):
        job_order(w)
    w = wf()
    w["jobs"]["test"]["needs"] = ["bild"]
    with pytest.raises(ValueError):
        job_order(w)


def test_deploy_that_only_needs_build():
    w = wf()
    w["jobs"]["deploy"]["needs"] = ["build"]
    assert check_workflow(w) == ["deploy job deploy does not wait for the secret scan",
                                 "deploy job deploy does not wait for the tests"]


def test_waiting_through_another_job_counts():
    w = wf()
    w["jobs"]["package"] = {"needs": ["test", "scan"], "steps": [{"run": "docker build ."}]}
    w["jobs"]["deploy"]["needs"] = ["package"]
    assert check_workflow(w) == []


def test_triggers_branch_and_plain_secrets():
    w = wf()
    w["on"] = ["push"]
    del w["jobs"]["deploy"]["if"]
    w["jobs"]["deploy"]["env"]["db_password"] = "hunter2-but-longer"
    out = check_workflow(w)
    assert out == ["deploy job deploy can run on any branch",
                   "job deploy has a plain secret: db_password",
                   "missing trigger: pull_request"]
    assert not any("hunter2" in p for p in out)


def test_missing_tests_scan_and_unknown_job():
    w = {"on": ["push", "pull_request"],
         "jobs": {"build": {"steps": [{"run": "make"}]},
                  "deploy-prod": {"needs": ["tests"], "if": "refs/heads/main", "steps": []}}}
    assert check_workflow(w) == ["no job runs the tests", "no job scans for secrets",
                                 "unknown job: deploy-prod needs tests"]


def test_a_cycle_is_reported_once():
    w = wf()
    w["jobs"]["build"]["needs"] = ["deploy"]
    assert check_workflow(w) == ["jobs form a cycle"]

import json
import re

from solution import run_agent


def done(answer, explain=False):
    ok = bool(re.search(r"\d", answer)) and "because" in answer.lower()
    if explain:
        return "" if ok else "the answer must give a number and a cause (use 'because')"
    return ok


TOOLS = {
    "search_tickets": lambda week: {"week": week, "tickets": [{"id": i, "text": "x" * 50} for i in range(30)]},
    "count_causes": lambda: {"late": 30, "damaged": 12, "other": 6},
    "check_deliveries": lambda region: {"late_share": 0.31, "region": region},
}


def scripted(*replies):
    replies, views = list(replies), []

    def model(view):
        views.append(dict(view))
        return replies.pop(0)
    model.views = views
    return model


def tool(name, notes, **args):
    return {"action": "tool", "tool": name, "args": args, "notes": notes}


def test_happy_path_with_notes():
    m = scripted(tool("search_tickets", "48 tickets this week", week="2026-W51"),
                 tool("count_causes", "late is the top cause"),
                 {"action": "finish", "answer": "Complaints rose because 30 orders were late.", "notes": "done"})
    r = run_agent("why did complaints go up?", m, TOOLS, done)
    assert r["status"] == "done" and r["steps"] == 3 and r["notes"] == "done"
    assert r["trace"] == [("tool", "search_tickets"), ("tool", "count_causes"), ("finish", None)]
    assert m.views[0] == {"goal": "why did complaints go up?", "notes": "", "last_result": None}
    assert m.views[2]["notes"] == "late is the top cause"
    assert m.views[2]["last_result"] == json.dumps({"damaged": 12, "late": 30, "other": 6}, sort_keys=True)


def test_long_results_are_cut_and_only_the_last_is_shown():
    m = scripted(tool("search_tickets", "n", week="W"), tool("count_causes", "n"),
                 {"action": "finish", "answer": "because 30 late", "notes": "n"})
    run_agent("g", m, TOOLS, done, max_result_chars=100)
    shown = m.views[1]["last_result"]
    assert len(shown) == 100 + len("...[cut]") and shown.endswith("...[cut]")
    assert "tickets" not in m.views[2]["last_result"]       # the old result is gone


def test_not_done_answers_are_sent_back():
    m = scripted({"action": "finish", "answer": "Complaints went up.", "notes": "a"},
                 {"action": "finish", "answer": "They went up because 30 deliveries were late.", "notes": "b"})
    r = run_agent("g", m, TOOLS, done)
    assert r["status"] == "done" and r["steps"] == 2
    assert m.views[1]["last_result"] == json.dumps({"error": "not done: the answer must give a number and a cause (use 'because')"})


def test_errors_become_results():
    m = scripted(tool("check_deliveries", "n"), tool("delete_all", "n"),
                 {"action": "finish", "answer": "because 3", "notes": "n"})
    run_agent("g", m, TOOLS, done)
    assert json.loads(m.views[1]["last_result"])["error"].startswith("TypeError: ")
    assert json.loads(m.views[2]["last_result"]) == {"error": "unknown tool delete_all"}


def test_step_limit():
    m = scripted(*[tool("count_causes", f"n{i}") for i in range(10)])
    r = run_agent("g", m, TOOLS, done, max_steps=4)
    assert r == {"status": "step_limit", "answer": None, "steps": 4, "notes": "n3", "trace": [("tool", "count_causes")] * 4}

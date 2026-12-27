"""Kora Assist as the prototype left it. It answers, and that is all it does.

launch_check.py calls create_app(world) and then app.handle(method, path, headers, body, now), which must return
(status, headers, body) with body a dict. Make it ready to launch: see the brief.
"""


class App:
    def __init__(self, world):
        self.world = world

    def handle(self, method, path, headers, body, now):
        if path == "/healthz":
            return 200, {}, {"ok": True}
        question = body["question"]
        docs = self.world.store.search(question, k=3)
        prompt = "\n".join(f"[{d['title']}] {d['text']}" for d in docs) + "\nQuestion: " + question
        r = self.world.providers["large"].complete(prompt, 60, now)
        return 200, {}, {"answer": r["text"], "sources": [d["id"] for d in docs], "model": "large"}


def create_app(world):
    return App(world)

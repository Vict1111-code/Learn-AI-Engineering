import json


class Crash(Exception):
    pass


class Executor:
    def __init__(self, task_id, plan, store):
        raise NotImplementedError

    def key(self, step_id):
        raise NotImplementedError

    def run(self, crash_at=None):
        raise NotImplementedError

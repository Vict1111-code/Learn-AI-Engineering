import hashlib
import json
import math
from pathlib import Path


def fingerprint(obj):
    raise NotImplementedError


class RunTracker:
    def __init__(self, path):
        self.path = Path(path)

    def log(self, params, metrics, data_version, note=""):
        raise NotImplementedError

    def runs(self):
        raise NotImplementedError

    def best(self, metric, higher_is_better=True):
        raise NotImplementedError

    def diff(self, run_id_a, run_id_b):
        raise NotImplementedError

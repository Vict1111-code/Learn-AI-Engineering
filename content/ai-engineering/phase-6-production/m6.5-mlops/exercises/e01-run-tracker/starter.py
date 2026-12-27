class RunTracker:
    def __init__(self):
        raise NotImplementedError

    def log(self, params, metrics, data_fingerprint, code_version):
        raise NotImplementedError

    def get(self, run_id):
        raise NotImplementedError

    def best(self, metric, mode="max", where=None):
        raise NotImplementedError

    def compare(self, a, b):
        raise NotImplementedError

    def reproducible(self, a, b):
        raise NotImplementedError

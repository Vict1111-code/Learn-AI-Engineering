class JobQueue:
    def __init__(self, max_attempts=3, base_delay=2):
        raise NotImplementedError

    def submit(self, job_id, payload, now):
        raise NotImplementedError

    def next_ready(self, now):
        raise NotImplementedError

    def fail(self, job_id, now, retryable=True):
        raise NotImplementedError

    def succeed(self, job_id):
        raise NotImplementedError

    def state(self, job_id):
        raise NotImplementedError

    def attempts(self, job_id):
        raise NotImplementedError

    def dead_letters(self):
        raise NotImplementedError

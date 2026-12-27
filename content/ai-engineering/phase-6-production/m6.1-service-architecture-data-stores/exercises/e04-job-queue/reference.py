class JobQueue:
    def __init__(self, max_attempts=3, base_delay=2):
        self.max_attempts, self.base_delay = max_attempts, base_delay
        self.jobs = {}
        self._order = 0
        self._dead = []

    def submit(self, job_id, payload, now):
        if job_id in self.jobs and self.jobs[job_id]["state"] != "dead":
            return False
        self._order += 1
        self.jobs[job_id] = {"payload": payload, "ready": now, "state": "queued", "attempts": 0, "order": self._order}
        return True

    def next_ready(self, now):
        ready = [(j["ready"], j["order"], jid) for jid, j in self.jobs.items() if j["state"] == "queued" and j["ready"] <= now]
        if not ready:
            return None
        _, _, jid = min(ready)
        self.jobs[jid]["state"] = "running"
        return jid

    def fail(self, job_id, now, retryable=True):
        j = self.jobs[job_id]
        j["attempts"] += 1
        if retryable and j["attempts"] < self.max_attempts:
            j["state"] = "queued"
            j["ready"] = now + self.base_delay * 2 ** (j["attempts"] - 1)
        else:
            j["state"] = "dead"
            self._dead.append(job_id)

    def succeed(self, job_id):
        self.jobs[job_id]["state"] = "done"

    def state(self, job_id):
        return self.jobs[job_id]["state"]

    def attempts(self, job_id):
        return self.jobs[job_id]["attempts"]

    def dead_letters(self):
        return list(self._dead)

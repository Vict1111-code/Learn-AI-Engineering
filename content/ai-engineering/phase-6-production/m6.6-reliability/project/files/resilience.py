"""Your resilience policy. This starting version calls the primary and waits as long as it takes.

Replace it: reliability_check.py runs sim.run(Policy()) and checks the results.
"""


class Policy:
    def handle(self, req, now, call):
        call("primary", 30)

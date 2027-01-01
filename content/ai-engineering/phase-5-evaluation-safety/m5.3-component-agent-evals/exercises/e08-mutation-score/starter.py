def run_suite(agent, tasks, checks):
    """For each check name, the ids of the tasks where it failed."""
    raise NotImplementedError


def mutation_report(agent, mutants, tasks, checks):
    """{"killed": {mutant: [checks that caught it]}, "survivors": [...], "score": ...}"""
    raise NotImplementedError


def idle_checks(report, checks):
    """The checks that caught no mutant."""
    raise NotImplementedError

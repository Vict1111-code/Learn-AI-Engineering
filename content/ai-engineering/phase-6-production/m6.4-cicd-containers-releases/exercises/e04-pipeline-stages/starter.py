def stages(pipeline):
    raise NotImplementedError


def downstream(pipeline, job):
    raise NotImplementedError


def run(pipeline, outcomes):
    raise NotImplementedError


def critical_path(pipeline, minutes):
    raise NotImplementedError

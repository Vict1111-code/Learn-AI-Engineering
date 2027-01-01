def incident_hours(incidents):
    """Every hour covered by the (start, end) incidents, ends included."""
    raise NotImplementedError


def hour_confusion(hours, alerts, incidents):
    """tp, fp, fn and tn, counting hours."""
    raise NotImplementedError


def scorecard(hours, alerts, incidents):
    """precision, recall, f1, accuracy and the accuracy of an alert that never fires."""
    raise NotImplementedError


def detection_delays(incidents, alerts):
    """Per incident, hours from its start to the first alert inside it, or None."""
    raise NotImplementedError

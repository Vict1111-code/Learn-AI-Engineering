def should_retrain(history, week, last_retrain_week, oov_alarm=0.02, psi_alarm=0.1, accuracy_floor=0.75,
                   cooldown=2, min_labelled=200, schedule=0):
    if last_retrain_week is not None and week - last_retrain_week < cooldown:
        return False, "cooldown"
    labelled = [h for h in history if h["accuracy"] is not None and h["labelled"] >= min_labelled]
    if not labelled:
        return False, "no labels yet"
    latest = labelled[-1]
    if latest["accuracy"] < accuracy_floor:
        return True, "accuracy below floor"
    if latest["oov_rate"] > oov_alarm or latest["psi"] > psi_alarm:
        return True, "labelled data drifted"
    if schedule > 0 and (last_retrain_week is None or week - last_retrain_week >= schedule):
        return True, "scheduled"
    return False, "no reason"


def first_alarm(history, oov_alarm=0.02, psi_alarm=0.1):
    for h in history:
        if h["oov_rate"] > oov_alarm or h["psi"] > psi_alarm:
            return h["week"]
    return None

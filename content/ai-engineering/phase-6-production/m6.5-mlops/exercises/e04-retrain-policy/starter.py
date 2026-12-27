def should_retrain(history, week, last_retrain_week, oov_alarm=0.02, psi_alarm=0.1, accuracy_floor=0.75,
                   cooldown=2, min_labelled=200, schedule=0):
    raise NotImplementedError


def first_alarm(history, oov_alarm=0.02, psi_alarm=0.1):
    raise NotImplementedError

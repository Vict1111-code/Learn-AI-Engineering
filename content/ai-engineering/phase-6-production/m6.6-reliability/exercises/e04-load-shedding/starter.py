class Shedder:
    def __init__(self, rate, burst, reserve=0.2):
        raise NotImplementedError

    def tokens(self, now):
        raise NotImplementedError

    def admit(self, priority, now):
        raise NotImplementedError

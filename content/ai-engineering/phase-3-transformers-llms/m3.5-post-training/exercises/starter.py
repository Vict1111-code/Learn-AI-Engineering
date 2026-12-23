def preference_probability(r_a, r_b):
    raise NotImplementedError


def fit_reward_model(good, bad, steps=2000, lr=0.5, l2=1e-3):
    raise NotImplementedError


def accuracy(w, good, bad):
    raise NotImplementedError


def agreement(a, b):
    raise NotImplementedError


def best_of_n(rewards):
    raise NotImplementedError

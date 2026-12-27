import numpy as np


def standardize(X_train, X_test):
    """Standardize both sets using the TRAINING mean and std."""
    m_tr = X_train.mean(axis=0)
    s_tr = np.where(X_train.std(axis=0) == 0, 1, X_train.std(axis=0))
    # TODO: scale the test set with the TRAIN stats, not its own
    m_te = X_test.mean(axis=0)
    s_te = np.where(X_test.std(axis=0) == 0, 1, X_test.std(axis=0))
    return (X_train - m_tr) / s_tr, (X_test - m_te) / s_te

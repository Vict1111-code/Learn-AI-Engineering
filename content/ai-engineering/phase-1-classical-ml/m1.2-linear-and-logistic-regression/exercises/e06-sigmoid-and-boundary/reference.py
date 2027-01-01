import numpy as np


def _sigmoid(z):
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    pos = z >= 0
    out[pos] = 1 / (1 + np.exp(-z[pos]))
    e = np.exp(z[~pos])
    out[~pos] = e / (1 + e)
    return out


def _logit(t):
    if not 0 < t < 1:
        raise ValueError("threshold must be strictly between 0 and 1")
    return float(np.log(t / (1 - t)))


def predict_probability(coefs, x):
    coef, intercept = coefs
    return _sigmoid(coef * np.asarray(x, dtype=float) + intercept)


def predict_class(coefs, x, threshold=0.5):
    return (predict_probability(coefs, x) >= threshold).astype(int)


def boundary_1d(coefs, threshold=0.5):
    coef, intercept = coefs
    if coef == 0:
        raise ValueError("a zero coefficient has no boundary")
    return float((_logit(threshold) - intercept) / coef)


def boundary_x2(w, x1, threshold=0.5):
    w0, w1, w2 = w
    if w2 == 0:
        raise ValueError("w2 is zero: the boundary is a vertical line")
    return (_logit(threshold) - w0 - w1 * np.asarray(x1, dtype=float)) / w2

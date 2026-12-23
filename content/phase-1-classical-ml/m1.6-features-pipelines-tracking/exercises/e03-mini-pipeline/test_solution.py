import numpy as np
import pytest
from solution import MiniPipeline, cross_val_scores

LOG = []


class Centre:
    def fit(self, X, y=None):
        LOG.append(("fit", len(X), float(np.mean(X))))
        self.mean_ = np.mean(X, axis=0)
        return self

    def transform(self, X):
        LOG.append(("transform", len(X), None))
        return X - self.mean_


class Double:
    def fit(self, X, y=None):
        self.seen_mean_ = float(np.mean(X))
        return self

    def transform(self, X):
        return X * 2


class SumModel:
    def fit(self, X, y):
        assert not hasattr(self, "offset_"), "the same model object was fitted twice"
        self.offset_ = float(np.mean(y))
        return self

    def predict(self, X):
        return X.sum(axis=1) + self.offset_


X = np.arange(12, dtype=float).reshape(6, 2)
Y = np.array([1.0, 2, 3, 4, 5, 6])


@pytest.fixture(autouse=True)
def clear():
    LOG.clear()


def make():
    return MiniPipeline([("centre", Centre()), ("double", Double()), ("model", SumModel())])


def test_steps_are_chained():
    p = make()
    assert p.fit(X, Y) is p
    assert p.predict(X) == pytest.approx(((X - X.mean(0)) * 2).sum(1) + 3.5)
    assert dict(p.steps)["double"].seen_mean_ == pytest.approx(0)   # it was fitted on centred data


def test_predict_never_fits():
    p = make().fit(X, Y)
    LOG.clear()
    p.predict(X[:1])
    assert [e[0] for e in LOG] == ["transform"]


def test_bad_steps_are_rejected():
    with pytest.raises(ValueError):
        MiniPipeline([])
    with pytest.raises(ValueError):
        MiniPipeline([("a", Double()), ("a", SumModel())])


def test_clone_of_a_fitted_pipeline_is_unfitted_and_independent():
    p = make().fit(X, Y)
    c = p.clone()
    assert not hasattr(dict(c.steps)["centre"], "mean_")
    c.fit(X + 100, Y)
    assert dict(p.steps)["centre"].mean_ == pytest.approx(X.mean(0))


def test_cross_validation_fits_only_on_the_other_folds():
    folds = np.array([0, 0, 1, 1, 2, 2])
    p = make()
    scores = cross_val_scores(p, X, Y, folds, lambda a, b: float(np.mean(np.abs(a - b))))
    fits = [e for e in LOG if e[0] == "fit"]
    assert len(scores) == 3 and [f[1] for f in fits] == [4, 4, 4]
    assert [f[2] for f in fits] == pytest.approx([X[folds != f].mean() for f in range(3)])
    assert not hasattr(dict(p.steps)["centre"], "mean_")


def test_scores_follow_sorted_fold_numbers():
    folds = np.array([5, 5, 2, 2, 9, 9])
    sizes = cross_val_scores(make(), X, Y, folds, lambda a, b: a.tolist())
    assert sizes == [[3, 4], [1, 2], [5, 6]]

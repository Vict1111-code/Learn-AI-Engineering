import numpy as np
from solution import bootstrap_sample, majority_vote, oob_predictions


def test_bootstrap_shape_with_replacement_and_oob():
    in_bag, oob = bootstrap_sample(1000, seed=0)
    assert len(in_bag) == 1000 and in_bag.min() >= 0 and in_bag.max() < 1000
    assert len(set(in_bag.tolist())) < 1000           # some repeats
    assert set(oob.tolist()) == set(range(1000)) - set(in_bag.tolist())
    assert np.all(np.diff(oob) > 0)


def test_oob_fraction_is_about_a_third():
    _, oob = bootstrap_sample(5000, seed=1)
    assert 0.33 < len(oob) / 5000 < 0.40               # about 1/e = 0.368


def test_reproducible():
    a = bootstrap_sample(50, 3)
    b = bootstrap_sample(50, 3)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])


def test_majority_vote_and_ties():
    preds = np.array([[0, 1, 2], [0, 1, 1], [1, 0, 1]])
    assert majority_vote(preds).tolist() == [0, 1, 1]
    assert majority_vote(np.array([[0, 2], [1, 2], [1, 1], [0, 1]])).tolist() == [0, 1]


def test_oob_predictions_only_vote_on_oob_rows():
    seen = []

    def fit_predict(in_bag, oob):
        assert not set(in_bag.tolist()) & set(oob.tolist())
        seen.append(len(oob))
        return np.ones(len(oob), int)

    out = oob_predictions(100, fit_predict, n_models=30, seed=0)
    assert len(seen) == 30
    assert set(out.tolist()) <= {-1, 1}
    assert (out == 1).sum() > 90                        # almost every row is OOB at least once


def test_rows_never_oob_are_minus_one():
    out = oob_predictions(5, lambda i, o: np.zeros(len(o), int), n_models=1, seed=0)
    in_bag, oob = bootstrap_sample(5, 0)
    assert (out[oob] == 0).all()
    mask = np.ones(5, bool); mask[oob] = False
    assert (out[mask] == -1).all()


def test_majority_across_models():
    # model 0 says 1 for everything, models 1 and 2 say 0 for everything
    def fp_factory():
        calls = {"i": 0}

        def fp(in_bag, oob):
            calls["i"] += 1
            return np.full(len(oob), 1 if calls["i"] == 1 else 0, int)
        return fp

    out = oob_predictions(200, fp_factory(), n_models=3, seed=0)
    both = [bootstrap_sample(200, s)[1] for s in range(3)]
    rows_all3 = set(both[0]) & set(both[1]) & set(both[2])
    assert all(out[i] == 0 for i in rows_all3)

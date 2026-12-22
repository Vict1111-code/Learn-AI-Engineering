import numpy as np
from solution import find_leaks, time_split


def test_clean_split():
    r = find_leaks([0, 1, 2], [3, 4], groups=[1, 2, 3, 4, 5], timestamps=[1, 2, 3, 4, 5])
    assert r == {"index_overlap": [], "group_overlap": [], "future_in_train": False, "clean": True}


def test_index_overlap():
    r = find_leaks([0, 1, 2], [2, 3])
    assert r["index_overlap"] == [2] and not r["clean"]


def test_group_overlap_same_customer_two_months():
    groups = ["a", "a", "b", "c"]          # rows 0 and 1 are customer a
    r = find_leaks([0, 2], [1, 3], groups=groups)
    assert r["group_overlap"] == ["a"] and not r["clean"]
    assert r["index_overlap"] == []


def test_future_in_train():
    ts = [1, 5, 2, 3]
    r = find_leaks([0, 1], [2, 3], timestamps=ts)  # train has t=5, test starts t=2
    assert r["future_in_train"] and not r["clean"]


def test_optional_inputs_default_clean():
    assert find_leaks([0], [1])["clean"]


def test_time_split_and_it_is_leak_free():
    ts = np.array([3, 1, 4, 1, 5, 9, 2, 6])
    tr, te = time_split(ts, cutoff=4)
    assert ts[tr].max() < 4 <= ts[te].min()
    assert tr.tolist() == sorted(tr.tolist()) and te.tolist() == sorted(te.tolist())
    assert find_leaks(tr, te, timestamps=ts)["clean"]

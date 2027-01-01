from solution import desired_replicas, simulate


def test_the_formula():
    assert desired_replicas(2, 0.9, 0.6, 1, 10) == 3            # ceil(2 * 1.5)
    assert desired_replicas(4, 0.3, 0.6, 1, 10) == 2
    assert desired_replicas(3, 0.62, 0.6, 1, 10) == 3           # within 10 %: leave it
    assert desired_replicas(3, 0.6, 0.6, 1, 10) == 3
    assert desired_replicas(2, 3.0, 0.6, 1, 3) == 3             # never above max
    assert desired_replicas(2, 0.01, 0.6, 1, 3) == 1            # never below min
    assert desired_replicas(10, 0.66, 0.6, 1, 20) == 11          # 11.000000000000002 in floats


def test_a_steady_load_changes_nothing():
    out = simulate([20] * 6, capacity=32, target=0.6, start=1, min_r=1, max_r=4, cold_start=3, cooldown=2)
    assert out == {"ready": [1] * 6, "overloaded_steps": 0, "replica_steps": 6}


# minutes of a Monday morning: in-flight requests per minute (synthetic)
MORNING = [15, 18, 60, 90, 90, 90, 90, 80, 40, 20, 18, 15, 15, 15]


def test_a_spike_waits_for_the_cold_start():
    out = simulate(MORNING, capacity=32, target=0.6, start=1, min_r=1, max_r=5, cold_start=3, cooldown=3)
    assert out["ready"] == [1, 1, 1, 1, 1, 4, 5, 5, 5, 5, 5, 1, 1, 1]
    assert out["overloaded_steps"] == 3                          # minutes 2, 3 and 4
    assert out["replica_steps"] == 37


def test_a_warm_minimum_covers_the_spike():
    out = simulate(MORNING, capacity=32, target=0.6, start=3, min_r=3, max_r=5, cold_start=3, cooldown=3)
    assert out["overloaded_steps"] == 0
    assert out["ready"][:3] == [3, 3, 3]


def test_cooldown_stops_flapping():
    wavy = [60, 10, 60, 10, 60, 10, 60, 10]
    calm = simulate(wavy, capacity=32, target=0.6, start=4, min_r=1, max_r=4, cold_start=2, cooldown=3)
    assert calm["ready"] == [4] * 8
    jumpy = simulate(wavy, capacity=32, target=0.6, start=4, min_r=1, max_r=4, cold_start=2, cooldown=1)
    assert jumpy["ready"] != [4] * 8 and jumpy["overloaded_steps"] > 0


def test_pending_replicas_are_not_ordered_twice():
    out = simulate([90, 90, 90, 90, 90], capacity=32, target=0.6, start=1, min_r=1, max_r=10,
                   cold_start=2, cooldown=5)
    assert out["ready"] == [1, 1, 5, 5, 5]

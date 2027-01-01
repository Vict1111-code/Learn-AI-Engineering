from solution import crossover_batch, decode_bound, decode_step_seconds, prefill_seconds, request_times

# an 8B model in 16-bit, shaped like Llama 3 8B, on a data-centre GPU (round numbers)
MODEL = {"params": 8e9, "weight_bytes": 16e9, "kv_bytes_per_token": 131072}
GPU = {"effective_flops": 400e12, "bandwidth": 2000e9, "overhead": 0.003}


def test_prefill_grows_with_the_prompt():
    assert prefill_seconds(8e9, 1000, 400e12) == 0.04
    assert prefill_seconds(8e9, 8000, 400e12) == 0.32


def test_a_decode_step_reads_the_weights_and_the_cache():
    assert round(decode_step_seconds(16e9, 131072, 1, 1000, 2000e9, overhead=0), 6) == 0.008066
    assert round(decode_step_seconds(16e9, 131072, 64, 2000, 2000e9), 4) == 0.0194


def test_one_request_alone():
    t = request_times(2000, 300, MODEL, GPU)
    assert t == {"ttft_ms": 91.2, "tpot_ms": 11.2, "total_ms": 3425.2, "gpu_tokens_per_s": 90}


def test_a_long_prompt_moves_the_first_token_not_the_speed():
    short = request_times(500, 300, MODEL, GPU)
    long = request_times(16000, 300, MODEL, GPU)
    assert long["ttft_ms"] - short["ttft_ms"] > 600
    assert long["tpot_ms"] - short["tpot_ms"] < 1.1


def test_batching_raises_throughput_far_more_than_it_slows_each_user():
    one = request_times(2000, 300, MODEL, GPU, batch=1)
    many = request_times(2000, 300, MODEL, GPU, batch=64)
    assert many["gpu_tokens_per_s"] / one["gpu_tokens_per_s"] > 30
    assert many["tpot_ms"] / one["tpot_ms"] < 2


def test_decode_is_memory_bound_until_a_large_batch():
    assert crossover_batch(8e9, 16e9, 400e12, 2000e9) == 200
    assert decode_bound(8e9, 16e9, 1, 400e12, 2000e9) == "memory"
    assert decode_bound(8e9, 16e9, 199, 400e12, 2000e9) == "memory"
    assert decode_bound(8e9, 16e9, 201, 400e12, 2000e9) == "compute"
    assert crossover_batch(8e9, 4e9, 400e12, 2000e9) == 50     # 4-bit weights: compute matters sooner

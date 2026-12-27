def attention_params(d, h, d_k, d_v):
    queries_and_keys = 2 * (d * h * d_k + h * d_k)
    values = d * h * d_v + h * d_v
    output = h * d_v * d + d
    return queries_and_keys + values + output


def feed_forward_params(d, d_ff):
    return d * d_ff + d_ff + d_ff * d + d


def layer_params(d, d_ff, h, d_k, d_v, decoder=False):
    attention = attention_params(d, h, d_k, d_v)
    if decoder:
        return 2 * attention + feed_forward_params(d, d_ff) + 3 * 2 * d
    return attention + feed_forward_params(d, d_ff) + 2 * 2 * d


def transformer_params(N, d, d_ff, h, d_k, d_v, vocab):
    layers = N * (layer_params(d, d_ff, h, d_k, d_v) + layer_params(d, d_ff, h, d_k, d_v, decoder=True))
    return layers + vocab * d


def vocab_range(N, d, d_ff, h, d_k, d_v, reported_millions):
    layers = transformer_params(N, d, d_ff, h, d_k, d_v, 0)
    low = (reported_millions - 0.5) * 1e6 - layers
    high = (reported_millions + 0.5) * 1e6 - layers
    return round(low / d), round(high / d)

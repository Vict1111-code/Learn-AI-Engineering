def attention_params(d, h, d_k, d_v):
    raise NotImplementedError


def feed_forward_params(d, d_ff):
    raise NotImplementedError


def layer_params(d, d_ff, h, d_k, d_v, decoder=False):
    raise NotImplementedError


def transformer_params(N, d, d_ff, h, d_k, d_v, vocab):
    raise NotImplementedError


def vocab_range(N, d, d_ff, h, d_k, d_v, reported_millions):
    raise NotImplementedError

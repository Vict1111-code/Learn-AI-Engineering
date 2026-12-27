def card_header(text):
    raise NotImplementedError


def license_answer(header, commercial):
    raise NotImplementedError


def parameters_from_config(config):
    raise NotImplementedError


def kv_bytes_per_token(config, bytes_per_number=2):
    raise NotImplementedError


def weights_gb(config, bits=16):
    raise NotImplementedError

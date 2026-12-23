def card_header(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    header, key = {}, None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.lstrip().startswith("- ") and key is not None:
            header.setdefault(key, [])
            if isinstance(header[key], list):
                header[key].append(line.strip()[2:].strip().strip("\"'"))
            continue
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = (part.strip() for part in line.split(":", 1))
            header[key] = value.strip("\"'") if value else []
    return header


def license_answer(header, commercial):
    name = str(header.get("license", "")).lower()
    if name in ("apache-2.0", "mit", "bsd-3-clause", "bsd-2-clause"):
        return "yes"
    if name.endswith(("-nc-4.0", "-nc-sa-4.0")):
        return "no" if commercial else "yes"
    return "read the terms"


def _head_dim(c):
    return c.get("head_dim") or c["hidden_size"] // c["num_attention_heads"]


def parameters_from_config(config):
    c = config
    d, h, kv, hd = c["hidden_size"], c["num_attention_heads"], c["num_key_value_heads"], _head_dim(c)
    bias = c.get("attention_bias") or c.get("model_type") == "qwen2"
    attention = d * h * hd + 2 * d * kv * hd + h * hd * d + ((h + 2 * kv) * hd if bias else 0)
    layer = attention + 3 * d * c["intermediate_size"] + 2 * d
    tables = c["vocab_size"] * d * (1 if c.get("tie_word_embeddings") else 2)
    return c["num_hidden_layers"] * layer + tables + d


def kv_bytes_per_token(config, bytes_per_number=2):
    return 2 * config["num_hidden_layers"] * config["num_key_value_heads"] * _head_dim(config) * bytes_per_number


def weights_gb(config, bits=16):
    return parameters_from_config(config) * bits / 8 / 1e9

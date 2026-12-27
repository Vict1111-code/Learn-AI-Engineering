import math

TIERS = {"standard": (1568, 1568), "high": (2576, 4784)}


def image_tokens(w, h):
    return math.ceil(w / 28) * math.ceil(h / 28)


def fit(w, h, tier):
    if not (1 <= w <= 8000 and 1 <= h <= 8000):
        raise ValueError("image dimensions must be between 1 and 8000 pixels")
    max_edge, max_tokens = TIERS[tier]
    s = min(1.0, max_edge / max(w, h))
    nw, nh = round(w * s), round(h * s)
    while image_tokens(nw, nh) > max_tokens:
        s *= 0.99
        nw, nh = round(w * s), round(h * s)
    return nw, nh, image_tokens(nw, nh)


def crop(w, h, box):
    left, top, right, bottom = box
    left, right = max(0, min(left, w)), max(0, min(right, w))
    top, bottom = max(0, min(top, h)), max(0, min(bottom, h))
    if right <= left or bottom <= top:
        raise ValueError("empty crop")
    return right - left, bottom - top


def plan(images, tier, budget):
    chosen, left = {}, budget
    for i, img in sorted(enumerate(images), key=lambda x: (x[1]["priority"], x[0])):
        w, h = crop(img["w"], img["h"], img["crop"]) if img.get("crop") else (img["w"], img["h"])
        fw, fh, t = fit(w, h, tier)
        if t <= left:
            chosen[i] = {"name": img["name"], "w": fw, "h": fh, "tokens": t}
            left -= t
    sent = [chosen[i] for i in range(len(images)) if i in chosen]
    return {"sent": sent, "skipped": [img["name"] for i, img in enumerate(images) if i not in chosen],
            "tokens": budget - left}


def cost(tokens, dollars_per_million):
    return round(tokens * dollars_per_million / 1_000_000, 6)

import json
import re
from collections import Counter

FALLBACK = {"category": "needs review", "tags": [], "language": None, "confidence": 0.0}


def parse_label(text, categories):
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("json: no object found")
    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError as e:
        raise ValueError(f"json: {e.msg}") from None
    if not isinstance(data, dict):
        raise ValueError("json: not an object")
    problems = []
    out = {}

    by_lower = {c.lower(): c for c in categories}
    cat = data.get("category")
    if not isinstance(cat, str):
        problems.append("category: missing or not a string")
    elif cat.lower() not in by_lower:
        problems.append(f'category: "{cat}" is not allowed')
    else:
        out["category"] = by_lower[cat.lower()]

    tags = data.get("tags")
    if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
        problems.append("tags: must be a list of strings")
    else:
        clean = []
        for t in tags:
            t = re.sub(r"\s+", "-", t.strip().lower())
            if t and t not in clean:
                clean.append(t)
        if len(clean) > 5:
            problems.append(f"tags: {len(clean)} tags, at most 5")
        out["tags"] = clean

    lang = data.get("language")
    if not isinstance(lang, str) or not re.fullmatch(r"[a-z]{2}", lang):
        problems.append("language: must be two lower-case letters")
    else:
        out["language"] = lang

    conf = data.get("confidence")
    if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not 0 <= conf <= 1:
        problems.append("confidence: must be a number from 0 to 1")
    else:
        out["confidence"] = conf

    if problems:
        raise ValueError("\n".join(problems))
    return out


def label_document(text, model, categories, max_repairs=1):
    system = ("Label the document. Reply with one JSON object with the fields category, tags (at most 5), "
              "language (two letters) and confidence (0 to 1). Allowed categories: " + ", ".join(categories) + ".")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": text}]
    calls = 0
    while True:
        reply = model(messages)
        calls += 1
        try:
            return {**parse_label(reply, categories), "calls": calls}
        except ValueError as e:
            if calls > max_repairs:
                return {**FALLBACK, "calls": calls}
            messages = messages + [
                {"role": "assistant", "content": reply},
                {"role": "user", "content": f"Your last reply was not valid.\n{e}\nReply with only the corrected JSON object."},
            ]


def label_report(labels):
    cats = Counter(l["category"] for l in labels)
    langs = Counter(l["language"] for l in labels if l["language"] is not None)
    tags = Counter(t for l in labels for t in l["tags"])
    top = sorted(tags.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
    return {"by_category": dict(cats), "by_language": dict(langs),
            "needs_review": cats.get("needs review", 0), "top_tags": top}

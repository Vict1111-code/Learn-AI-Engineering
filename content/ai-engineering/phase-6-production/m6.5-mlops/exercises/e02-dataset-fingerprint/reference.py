import hashlib
import json


def row_hash(row, fields):
    return hashlib.sha256(json.dumps([row[f] for f in fields]).encode()).hexdigest()


def fingerprint(rows, fields):
    return hashlib.sha256("\n".join(sorted(row_hash(r, fields) for r in rows)).encode()).hexdigest()


def diff(old, new, key, fields):
    a = {r[key]: row_hash(r, fields) for r in old}
    b = {r[key]: row_hash(r, fields) for r in new}
    return {"added": sorted(set(b) - set(a)), "removed": sorted(set(a) - set(b)),
            "changed": sorted(k for k in set(a) & set(b) if a[k] != b[k])}


def summary(old, new, key, fields):
    d = diff(old, new, key, fields)
    same = fingerprint(old, fields) == fingerprint(new, fields)
    return f"+{len(d['added'])} -{len(d['removed'])} ~{len(d['changed'])}, same fingerprint: {'yes' if same else 'no'}"

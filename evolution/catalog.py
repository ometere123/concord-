"""QPP catalog projection. No source execution or target layout inference."""

import json, hashlib


def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError("Duplicate JSON property")
    return dict(items)


def extract(raw, path):
    if len(raw) > 4000000:
        raise ValueError("Catalog too large")
    text = raw.decode().lstrip()
    if text.startswith("/*"):
        text = text.split("*/", 1)[-1]
    obj = json.loads(text, object_pairs_hook=unique)
    for part in path.split("/"):
        obj = obj[part]
        if "children" in obj:
            obj = obj["children"]
    if obj["type"] not in ("sensor", "actuator", "attribute") or not all(
        type(obj[k]) == str and obj[k] for k in ["unit", "datatype"]
    ):
        raise ValueError("Unsupported leaf")
    return dict(
        path=path,
        sha256=hashlib.sha256(raw).hexdigest(),
        kind=obj["type"],
        unit=obj["unit"],
        datatype=obj["datatype"],
    )


def bind(model, old, new, path):
    return dict(model, signal=[extract(blob, path) for blob in [old, new]])

"""Count catalog leaves and check all supported projections without redistributing catalogs."""

import sys, json, hashlib
from collections import Counter
from pathlib import Path
from .catalog import unique, extract
from .run import analyze, read


def leaves(obj, prefix=""):
    for name, node in obj.items():
        path = prefix + name
        if "children" in node:
            yield from leaves(node["children"], path + "/")
        else:
            yield path, node


for filename in sys.argv[1:]:
    raw = read(filename, 4000000)
    text = raw.decode().lstrip()
    model = json.loads(Path("evolution/sample.json").read_text())
    counts = Counter()
    examples = []
    for path, node in leaves(
        json.loads(
            text.split("*/", 1)[-1] if text.startswith("/*") else text,
            object_pairs_hook=unique,
        )
    ):
        counts["leaves"] += 1
        if not all(node.get(k) for k in ("datatype", "unit", "type")):
            counts["missing_metadata"] += 1
            continue
        try:
            fact = extract(raw, path)
        except (KeyError, ValueError):
            counts["unsupported"] += 1
            continue
        assert (
            fact["unit"] == node["unit"]
            and fact["datatype"] == node["datatype"]
            and fact["kind"] == node["type"]
        )
        report = analyze(dict(model, signal=[fact, fact]))
        assert report["checked"] and report["replayed"]
        counts["identity_checked"] += 1
        changed = dict(fact, unit=fact["unit"] + "-mutated")
        mutant = analyze(dict(model, signal=[fact, changed]))
        counts[
            "unit_mutant_rejected" if mutant["status"] == "NO_STRATEGY" else "survived"
        ] += 1
        if len(examples) < 2:
            examples.append(fact)
    print(
        json.dumps(
            dict(
                file=Path(filename).name,
                sha256=hashlib.sha256(raw).hexdigest(),
                counts=counts,
                examples=examples,
            )
        )
    )

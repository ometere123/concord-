"""Compact bounded loss certificates.

Only report the reachable version vectors and remaining move budgets. The
verifier reconstructs every enabled transition using its event interpreter.
"""

from .core import canonical

MAX_BYTES = 65536
MAX_STATES = 1024
SCHEMA = "graph-loss/2"


def compact_loss(model, proof):
    names = sorted(model["components"])
    indexes = {
        name: {
            version: index for index, version in enumerate(model["components"][name])
        }
        for name in names
    }
    rows = [
        [node["remaining"], *(indexes[name][node["state"][name]] for name in names)]
        for node in proof["nodes"].values()
    ]
    return {
        "schema": SCHEMA,
        "digest": proof["digest"],
        "states": sorted(rows),
        "initialBlocked": proof["initialBlocked"],
    }


def verify_compact(model, proof, model_digest, allowed, failure):
    """Validate reachable-set closure and absence of a goal within the bound.

    Callers validate the model and supply checker-specific transition and event
    semantics. No solver search, transition classifications or memo table are
    trusted here.
    """
    if (
        type(proof) is not dict
        or set(proof) != {"schema", "digest", "states", "initialBlocked"}
        or proof["schema"] != SCHEMA
        or proof["digest"] != model_digest
    ):
        return False
    rows = proof["states"]
    if type(rows) is not list or len(rows) > MAX_STATES:
        return False
    names = sorted(model["components"])
    versions = [model["components"][name] for name in names]
    horizon = model["horizon"]
    claimed = set()
    for row in rows:
        if (
            type(row) is not list
            or len(row) != len(names) + 1
            or any(type(element) is not int for element in row)
            or not 0 <= row[0] <= horizon
            or any(
                not 0 <= index < len(domain) for index, domain in zip(row[1:], versions)
            )
        ):
            return False
        claimed.add(tuple(row))
    if len(claimed) != len(rows) or rows != sorted(rows):
        return False

    start = model["initial"]
    blocked = failure(model, None, start)
    if proof["initialBlocked"] != blocked:
        return False
    if blocked:
        return not claimed
    if len(canonical(proof)) > MAX_BYTES:
        return False

    indexes = [
        {version: index for index, version in enumerate(domain)} for domain in versions
    ]
    pending = [(start, horizon)]
    visited = set()
    while pending:
        state, remaining = pending.pop()
        row = (remaining, *(table[state[name]] for name, table in zip(names, indexes)))
        if row in visited:
            continue
        if row not in claimed or state == model["goal"]:
            return False
        visited.add(row)
        if remaining:
            pending.extend(
                (target, remaining - 1)
                for target in allowed(model, state)
                if failure(model, state, target) is None
            )
    return visited == claimed

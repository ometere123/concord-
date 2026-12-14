import hashlib
import json


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def validate(m):
    flags = {"observe", "reverse", "allowC", "allowS"}
    if type(m) != dict or (set(m) - {"signal", "transfer"}) != flags | {
        "schema",
        "operation",
        "source",
        "endpoint",
        "clients",
        "servers",
        "horizon",
    }:
        raise ValueError("Incomplete or unsupported model")
    if "transfer" in m and type(m["transfer"]) != bool:
        raise ValueError("Missing record transfer rule")
    if "signal" in m:
        rows = m["signal"]
        if type(rows) != list or len(rows) != 2:
            raise ValueError("Two catalog projections required")
        for r in rows:
            if (
                type(r) != dict
                or set(r) != {"path", "sha256", "kind", "unit", "datatype"}
                or not all(type(v) == str and 0 < len(v) < 256 for v in r.values())
                or len(r["sha256"]) != 64
                or any(ch not in "0123456789abcdef" for ch in r["sha256"])
                or r["kind"] not in ("sensor", "attribute", "actuator")
            ):
                raise ValueError("Unsupported signal")
    if m["schema"] != "concord/1" or m["operation"] != "increment":
        raise ValueError("Unsupported semantics")

    def string(s):
        return type(s) == str and 0 < len(s) <= 160 and s.isprintable()

    if not all(string(m[k]) for k in ("source", "endpoint")) or any(
        type(m[k]) != bool for k in flags
    ):
        raise ValueError("Invalid declarations")
    if type(m["horizon"]) != int or not 0 <= m["horizon"] <= 5:
        raise ValueError("Horizon must be 0–5")
    for side, fields in [("clients", {"fresh"}), ("servers", {"attempt", "durable"})]:
        if type(m[side]) != list or len(m[side]) != 2:
            raise ValueError("Two versions required")
        for row in m[side]:
            if (
                type(row) != dict
                or set(row) != fields | {"wire", "unit", "max"}
                or any(type(row[k]) != bool for k in fields)
            ):
                raise ValueError("Missing lifecycle facts")
            if (
                row["wire"] not in ("u32le", "u16le")
                or not string(row["unit"])
                or type(row["max"]) != int
                or not 1 <= row["max"] < 65536
            ):
                raise ValueError("Unknown representation, unit or finite domain")


def branches(m):
    return {"absent": [0], "committed": [1]} if m["observe"] else {"ambiguous": [0, 1]}


def effects(c, s, world, action):
    ledger = set()

    def commit(attempt):
        ledger.add(attempt if s["attempt"] else 42)

    if world:
        commit(100)
    previous = len(ledger)
    if not s["durable"]:
        ledger.clear()
    before = len(ledger)
    if action == "retry":
        commit(100 + int(c["fresh"]))
    return previous + len(ledger) - before


def signal_ok(m, i, j):
    if "signal" not in m:
        return True
    return all(
        m["signal"][i][k] == m["signal"][j][k]
        for k in ["path", "kind", "unit", "datatype"]
    )


def inspect_pair(m, i, j):
    c, s = m["clients"][i], m["servers"][j]
    return dict(
        pair=[i + 1, j + 1],
        wire=c["wire"] == s["wire"],
        contract=signal_ok(m, i, j) and c["unit"] == s["unit"] and c["max"] <= s["max"],
        retryEffects=effects(c, s, 1, "retry"),
    )


def explain(m, first):
    a = int(m["reverse"])
    b = 1 - a
    path = [(a, a), (b, a) if first == "client" else (a, b), (b, b)]
    row = {"order": first, "path": [[i + 1, j + 1] for i, j in path]}
    if not m["allowC" if first == "client" else "allowS"]:
        return dict(row, reason="excluded", stage=0)
    if m["horizon"] < 5:
        return dict(row, reason="horizon", stage=0)
    for stage, (i, j) in enumerate(path, 1):
        p = inspect_pair(m, i, j)
        for key in ("wire", "contract"):
            if not p[key]:
                return dict(row, reason=key, stage=stage)
        if not m["observe"]:
            if p["retryEffects"] != 1:
                return dict(row, reason="ambiguous retry", stage=stage)
            if "transfer" in m and stage > 1 and path[stage - 2][1] != j:
                outgoing = m["servers"][a]
                if not (
                    m["transfer"]
                    and outgoing["durable"]
                    and outgoing["attempt"] == m["servers"][b]["attempt"]
                ):
                    return dict(row, reason="handover", stage=stage)
    return dict(row, reason="robust", stage=3)


def solve(m):
    try:
        validate(m)
    except ValueError as e:
        return dict(status="UNKNOWN", reason=str(e))
    a = int(m["reverse"])
    b = 1 - a

    def search(i, j, left, previous):
        p = inspect_pair(m, i, j)
        if left < 1 or not p["wire"] or not p["contract"]:
            return None
        node = dict(pair=p["pair"], observations={})
        if "transfer" in m and previous != j:
            node["pendingFrom"] = previous + 1
            prior = m["servers"][previous]
            if not m["observe"] and (
                not m["transfer"]
                or not prior["durable"]
                or prior["attempt"] != m["servers"][j]["attempt"]
            ):
                return None
        for label, worlds in branches(m).items():
            for action in (
                ("skip", "retry") if "pendingFrom" in node else ("retry", "skip")
            ):
                if all(
                    effects(m["clients"][i], m["servers"][j], w, action) == 1
                    for w in worlds
                ):
                    node["observations"][label] = dict(worlds=worlds, action=action)
                    break
            else:
                return None
        if i == j == b:
            return dict(node, move="finish")
        for move, x, y in [("client", b, j), ("server", i, b)]:
            if (x, y) == (i, j) or (i == j and not m["allow" + move[0].upper()]):
                continue
            child = search(x, y, left - 2, j)
            if child:
                return dict(node, move=move, next=child)

    root = search(a, a, m["horizon"], a)
    pairs = [inspect_pair(m, i, j) for i, j in [(a, a), (a, b), (b, a), (b, b)]]
    witness = None
    for k, p in enumerate(pairs):
        if (
            (k == 1 and not m["allowS"])
            or (k == 2 and not m["allowC"])
            or (k == 3 and not (m["allowC"] or m["allowS"]))
        ):
            continue
        if p["wire"] and p["contract"] and p["retryEffects"] == 2:
            i, j = p["pair"]
            witness = dict(
                pair=[i, j],
                request=42,
                property="exactly one effect under blind retry",
                events=[
                    ["receive 100", 0],
                    ["commit", 1],
                    ["interrupt before reply", 1],
                    ["retry " + str(100 + int(m["clients"][i - 1]["fresh"])), 2],
                ],
            )
            break
    if "transfer" in m:
        for idx in ([1] if m["allowS"] else []) + ([3] if m["allowC"] else []):
            p = pairs[idx]
            i, j = p["pair"]
            prior, current = m["servers"][a], m["servers"][b]
            lost = (
                not m["transfer"]
                or not prior["durable"]
                or prior["attempt"] != current["attempt"]
            )
            path = [pairs[0]] + ([pairs[2]] if idx == 3 else []) + [p]
            if lost and all(t["wire"] and t["contract"] for t in path):
                witness = dict(
                    pair=[i, j],
                    request=42,
                    property="pending effect survives server replacement",
                    events=[
                        ["receive 100", 0],
                        ["commit", 1],
                        ["interrupt before reply", 1],
                        [f"replace S{a+1} with S{b+1}", 1],
                        ["retry " + str(100 + int(m["clients"][i - 1]["fresh"])), 2],
                    ],
                )
                break
    orders = [explain(m, first) for first in ("client", "server")]
    return dict(
        orders=orders,
        loss=None if root else dict(schema="loss/1", digest=digest(m), orders=orders),
        status="PASS" if root else "NO_STRATEGY",
        digest=digest(m),
        initial=[a + 1, a + 1],
        horizon=m["horizon"],
        pairs=pairs,
        witness=witness,
        certificate=(
            dict(schema="policy/1", digest=digest(m), root=root) if root else None
        ),
    )

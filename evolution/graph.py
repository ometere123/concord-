"""Finite graph release game with serial recovery at every version boundary."""

from .core import canonical, digest
from .graphcodec import compact_loss

SCHEMA = "concord/graph-1"
MAX_NODES = 1024


def validate(m):
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    def name(value):
        return type(value) is str and 0 < len(value) <= 160 and value.isprintable()

    require(
        type(m) is dict
        and set(m)
        == {"schema", "components", "initial", "goal", "moves", "horizon", "links"}
        and m["schema"] == SCHEMA,
        "Invalid graph schema",
    )
    components = m["components"]
    require(
        type(components) is dict and 1 <= len(components) <= 16,
        "Expected 1–16 components",
    )
    require(
        type(m["horizon"]) is int and 0 <= m["horizon"] <= 24, "Expected horizon 0–24"
    )
    for key in ("initial", "goal", "moves"):
        require(
            type(m[key]) is dict and set(m[key]) == set(components),
            "Incomplete component map",
        )
    for component, versions in components.items():
        require(
            name(component)
            and type(versions) is list
            and 1 <= len(versions) <= 8
            and all(name(v) for v in versions)
            and len(set(versions)) == len(versions),
            "Invalid versions",
        )
        require(
            all(m[key][component] in versions for key in ("initial", "goal")),
            "Unknown endpoint version",
        )
        moves = m["moves"][component]
        require(
            type(moves) is list
            and len(moves) <= 24
            and all(
                type(edge) is list
                and len(edge) == 2
                and all(v in versions for v in edge)
                and edge[0] != edge[1]
                for edge in moves
            ),
            "Invalid moves",
        )
        require(len({tuple(edge) for edge in moves}) == len(moves), "Repeated move")
    require(
        type(m["links"]) is list and len(m["links"]) <= 32, "Expected at most 32 links"
    )
    ids = set()
    for link in m["links"]:
        require(
            type(link) is dict
            and set(link) - {"provenance", "pending", "allowedPairs", "ipc"}
            == {
                "id",
                "client",
                "server",
                "operation",
                "offers",
                "accepts",
                "observe",
                "transfer",
            },
            "Invalid communication link",
        )
        require(
            name(link["id"]) and link["id"] not in ids, "Duplicate or invalid link id"
        )
        ids.add(link["id"])
        require(
            all(
                type(link[k]) is str and link[k] in components
                for k in ("client", "server")
            ),
            "Unknown link endpoint",
        )
        if "allowedPairs" in link:
            pairs = link["allowedPairs"]
            require(
                type(pairs) is list
                and len(pairs) <= 64
                and all(
                    type(pair) is list
                    and len(pair) == 2
                    and pair[0] in components[link["client"]]
                    and pair[1] in components[link["server"]]
                    for pair in pairs
                ),
                "Invalid architectural permission",
            )
        require(
            link["operation"] in ("increment", "write", "actuate"),
            "Unsupported operation",
        )
        require(
            all(type(link[k]) is bool for k in ("observe", "transfer"))
            and type(link.get("pending", True)) is bool,
            "Invalid lifecycle facts",
        )
        if "ipc" in link:
            ipc = link["ipc"]
            require(
                type(ipc) is dict
                and set(ipc) == {"channelUnblock", "pulseRevalidate", "disconnect"}
                and type(ipc["channelUnblock"]) is bool
                and ipc["disconnect"] in ("retain", "forget"),
                "Unsupported IPC lifecycle",
            )
            guards = ipc["pulseRevalidate"]
            require(
                type(guards) is bool
                or (
                    type(guards) is dict
                    and set(guards) == set(components[link["server"]])
                    and all(type(v) is bool for v in guards.values())
                ),
                "Missing per-version unblock guard",
            )
        for side, endpoint, fields in (
            ("offers", "client", {"fresh"}),
            ("accepts", "server", {"durable", "key"}),
        ):
            table = link[side]
            require(
                type(table) is dict and set(table) == set(components[link[endpoint]]),
                "Every version needs a contract",
            )
            for fact in table.values():
                require(
                    type(fact) is dict
                    and (set(fact) - ({"effect"} if side == "accepts" else set()))
                    == fields | {"wire", "unit", "min", "max"},
                    "Invalid contract",
                )
                require(
                    all(name(fact[k]) for k in ("wire", "unit"))
                    and type(fact["min"]) is int
                    and type(fact["max"]) is int
                    and -(2**31) <= fact["min"] <= fact["max"] < 2**32,
                    "Unsupported domain",
                )
                require(
                    "effect" not in fact
                    or fact["effect"] in ("add", "replace", "actuate"),
                    "Unsupported effect",
                )
                require(
                    (
                        type(fact.get("fresh")) is bool
                        if side == "offers"
                        else type(fact.get("durable")) is bool
                        and fact["key"] in ("logical", "attempt")
                    ),
                    "Unsupported record semantics",
                )
    require(len(canonical(m)) <= 65536, "Graph exceeds canonical size limit")


def link_runs(model, before, after):
    for link in model["links"]:
        client, server = link["client"], link["server"]
        yield link, "steady", link["offers"][after[client]], link["accepts"][
            after[server]
        ], None
        if (
            link.get("pending", True)
            and before is not None
            and (before[client], before[server]) != (after[client], after[server])
        ):
            yield link, "pending", link["offers"][before[client]], link["accepts"][
                after[server]
            ], link["accepts"][before[server]]


def assess(model, before, after):
    recovery = {}
    for link, kind, offer, accept, old in link_runs(model, before, after):
        pair = [after[link["client"]], after[link["server"]]]
        if "allowedPairs" in link and pair not in link["allowedPairs"]:
            return None, [link["id"], kind, "architectural permission"]
        if offer["wire"] != accept["wire"]:
            return None, [link["id"], kind, "wire"]
        if (
            offer["unit"] != accept["unit"]
            or not accept["min"] <= offer["min"] <= offer["max"] <= accept["max"]
        ):
            return None, [link["id"], kind, "contract"]
        expected = {"increment": "add", "write": "replace", "actuate": "actuate"}[
            link["operation"]
        ]
        if accept.get("effect", expected) != expected:
            return None, [link["id"], kind, "effect contract"]
        ipc = link.get("ipc")
        if ipc and ipc["channelUnblock"]:
            guard = ipc["pulseRevalidate"]
            if not (guard if type(guard) is bool else guard[after[link["server"]]]):
                return None, [link["id"], kind, "stale unblock"]
        # The pending envelope retains its old encoding. The recovering client chooses its new attempt ID.
        fresh = link["offers"][after[link["client"]]]["fresh"]
        retained = accept["durable"]
        if old is not None and before[link["server"]] != after[link["server"]]:
            retained &= (
                old["durable"] and link["transfer"] and old["key"] == accept["key"]
            )
        if ipc and ipc["disconnect"] == "forget":
            retained = False
        recognizes = retained and (accept["key"] == "logical" or not fresh)
        # An explicitly declared pure replacement can repeat the same value.
        idempotent = link["operation"] == "write" and accept.get("effect") == "replace"
        if not link["observe"] and not (recognizes or idempotent):
            return None, [link["id"], kind, "ambiguous commit"]
        recovery.setdefault(link["id"], {})[kind] = (
            {"absent": "retry", "committed": "skip"}
            if link["observe"]
            else {"ambiguous": "retry"}
        )
    return recovery, None


def diagnostic(path, blocked):
    witness = {"path": path, "failure": blocked}
    if blocked[2] == "ambiguous commit":
        witness.update(
            events=["receive", "commit", "interruption", "retry", "commit"],
            effects=[0, 1, 1, 1, 2],
        )
    elif blocked[2] == "stale unblock":
        witness["events"] = [
            "receive request A (rcvid 42)",
            "queue unblock for A",
            "reply to A",
            "receive request B (rcvid 42)",
            "deliver stale unblock for A",
            "terminate B before handling it",
        ]
        witness["effects"] = [0, 0, 1, 1, 1, 1]
    return witness


def solve(model):
    try:
        validate(model)
    except (ValueError, TypeError, RecursionError) as error:
        return {"status": "UNKNOWN", "reason": str(error)}
    components = sorted(model["components"])
    initial = model["initial"]
    horizon = model["horizon"]
    nodes = {}
    memo = {}
    witness = None
    explored = 0

    def visit(state, remaining, path):
        nonlocal witness, explored
        token = (tuple(state[c] for c in components), remaining)
        if token in memo:
            return memo[token]
        if len(nodes) >= MAX_NODES:
            raise OverflowError("State budget exhausted")
        node_id = str(len(nodes))
        node = nodes[node_id] = {"state": state, "remaining": remaining, "choices": []}
        if state == model["goal"]:
            memo[token] = (True, node_id)
            return memo[token]
        if remaining:
            candidates = []
            for component in components:
                for current, dest in model["moves"][component]:
                    if state[component] != current:
                        continue
                    target = dict(state, **{component: dest})
                    explored += 1
                    if explored > 12000:
                        raise OverflowError("Transition budget exhausted")
                    recovery, blocked = assess(model, state, target)
                    candidates.append((target, recovery, blocked))
                    if blocked is not None and witness is None:
                        witness = diagnostic(path + [target], blocked)
            for target, recovery, blocked in candidates:
                if blocked is None:
                    win, child = visit(target, remaining - 1, path + [target])
                    row = {"target": target, "recovery": recovery, "next": child}
                    if win:
                        node["choices"] = [row]
                        memo[token] = (True, node_id)
                        return memo[token]
                else:
                    row = {"target": target, "blocked": blocked}
                node["choices"].append(row)
        memo[token] = (False, node_id)
        return memo[token]

    try:
        own, blocked = assess(model, None, initial)
        if blocked:
            witness = diagnostic([initial], blocked)
            win, root = False, None
        else:
            win, root = visit(initial, horizon, [initial])
    except OverflowError as error:
        return {"status": "UNKNOWN", "reason": str(error)}
    # Only serialize nodes needed by the proof. Losing exploratory branches
    # encountered while finding a winner remain available via the witness.
    needed = {}

    def collect(key):
        if key is not None and key not in needed:
            needed[key] = nodes[key]
            for row in nodes[key]["choices"]:
                collect(row.get("next"))

    collect(root)
    proof = {
        "schema": "graph-policy/1" if win else "graph-loss/1",
        "digest": digest(model),
        "nodes": needed,
        "root": root,
        "initialRecovery": own,
        "initialBlocked": blocked,
    }
    if not win and len(canonical(proof)) > 8192:
        proof = compact_loss(model, proof)
    if len(canonical(proof)) > 65536:
        return {
            "status": "UNKNOWN",
            "reason": "Proof exceeds the 64 KiB certificate limit",
        }
    return {
        "status": "PASS" if win else "NO_STRATEGY",
        "digest": proof["digest"],
        "certificate": proof if win else None,
        "loss": None if win else proof,
        "witness": witness,
        "stats": {"states": len(nodes), "transitions": explored, "horizon": horizon},
    }

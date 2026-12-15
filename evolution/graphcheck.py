"""Proof and trace interpreter. Does not call the transition search."""

from .core import canonical, digest
from .graph import validate
from .graphcodec import SCHEMA as COMPACT_LOSS, verify_compact


def executions(model, start, state):
    for link in model["links"]:
        c, s = link["client"], link["server"]
        source = link["offers"][state[c]]
        receiver = link["accepts"][state[s]]
        jobs = [("steady", source, state[s])]
        if (
            start
            and link.get("pending", True)
            and (start[c] != state[c] or start[s] != state[s])
        ):
            jobs.append(("pending", link["offers"][start[c]], start[s]))
        for mode, payload, origin in jobs:
            name = link["id"]
            if (
                "allowedPairs" in link
                and [state[c], state[s]] not in link["allowedPairs"]
            ):
                yield name, mode, "architectural permission", None
                continue
            if payload["wire"] != receiver["wire"]:
                yield name, mode, "wire", None
                continue
            if (
                payload["unit"] != receiver["unit"]
                or receiver["min"] > payload["min"]
                or receiver["max"] < payload["max"]
            ):
                yield name, mode, "contract", None
                continue
            effect = receiver.get("effect")
            if effect is not None and (link["operation"], effect) not in (
                ("increment", "add"),
                ("write", "replace"),
                ("actuate", "actuate"),
            ):
                yield name, mode, "effect contract", None
                continue
            settings = link.get("ipc", {})
            guard = settings.get("pulseRevalidate", True)
            revalidates = guard[state[s]] if isinstance(guard, dict) else guard
            if settings.get("channelUnblock") and not revalidates:
                yield name, mode, "stale unblock", None
                continue
            previous = link["accepts"][origin]
            result = {}
            for committed in (False, True):
                ledger = set()
                count = int(committed)
                if (
                    committed
                    and settings.get("disconnect") != "forget"
                    and previous["durable"]
                    and receiver["durable"]
                    and (
                        origin == state[s]
                        or (link["transfer"] and previous["key"] == receiver["key"])
                    )
                ):
                    ledger.add(42 if previous["key"] == "logical" else 100)
                attempt = (
                    42
                    if receiver["key"] == "logical"
                    else (101 if source["fresh"] else 100)
                )
                if effect == "replace":
                    # The retried envelope assigns the same value, with no counted side effects.
                    result[committed] = {"retry": 1, "skip": int(committed)}
                    continue
                result[committed] = {
                    "retry": count + int(attempt not in ledger),
                    "skip": count,
                }
            if not link["observe"] and result[True]["retry"] != 1:
                yield name, mode, "ambiguous commit", result
            else:
                yield name, mode, None, result


def allowed(model, before):
    return [
        dict(before, **{component: dest})
        for component in sorted(model["components"])
        for origin, dest in model["moves"][component]
        if before[component] == origin
    ]


def failure(model, before, after):
    return next(
        (
            [name, mode, err]
            for name, mode, err, _ in executions(model, before, after)
            if err
        ),
        None,
    )


def recovery_ok(model, before, after, choices):
    if type(choices) is not dict or set(choices) != {
        link["id"] for link in model["links"]
    }:
        return False
    observed = {link["id"]: link["observe"] for link in model["links"]}
    expected_modes = {name: set() for name in choices}
    for name, mode, err, results in executions(model, before, after):
        expected_modes[name].add(mode)
        if err:
            return False
        policy = choices[name][mode]
        groups = (
            {"absent": [False], "committed": [True]}
            if observed[name]
            else {"ambiguous": [False, True]}
        )
        if set(policy) != set(groups):
            return False
        for label, worlds in groups.items():
            if any(results[world].get(policy[label]) != 1 for world in worlds):
                return False
    return all(set(choices[name]) == modes for name, modes in expected_modes.items())


def check(model, proof):
    try:
        validate(model)
        if isinstance(proof, dict) and proof.get("schema") == COMPACT_LOSS:
            return verify_compact(model, proof, digest(model), allowed, failure)
        if (
            set(proof)
            != {
                "schema",
                "digest",
                "root",
                "nodes",
                "initialRecovery",
                "initialBlocked",
            }
            or proof["schema"] not in ("graph-policy/1", "graph-loss/1")
            or proof["digest"] != digest(model)
            or len(canonical(proof)) > 65536
            or type(proof["nodes"]) is not dict
            or len(proof["nodes"]) > 1024
        ):
            return False
        win = proof["schema"] == "graph-policy/1"
        start = model["initial"]
        blocked = failure(model, None, start)
        if blocked:
            return (
                not win
                and proof["root"] is None
                and not proof["nodes"]
                and proof["initialRecovery"] is None
                and proof["initialBlocked"] == blocked
            )
        if proof["initialBlocked"] is not None or not recovery_ok(
            model, None, start, proof["initialRecovery"]
        ):
            return False
        visited = set()

        def visit(key, state, remaining):
            node = proof["nodes"][key]
            if (
                set(node) != {"state", "remaining", "choices"}
                or node["state"] != state
                or type(node["remaining"]) is not int
                or node["remaining"] != remaining
                or type(node["choices"]) is not list
            ):
                return False
            if key in visited:
                return True
            visited.add(key)
            choices = node["choices"]
            if state == model["goal"]:
                return win and not choices
            if not remaining:
                return not win and not choices
            targets = allowed(model, state)
            if win:
                if len(choices) != 1 or choices[0]["target"] not in targets:
                    return False
            elif [row["target"] for row in choices] != targets:
                return False
            for row in choices:
                target = row["target"]
                blocked = failure(model, state, target)
                if "blocked" in row:
                    if (
                        win
                        or blocked is None
                        or set(row) != {"target", "blocked"}
                        or row["blocked"] != blocked
                    ):
                        return False
                elif (
                    set(row) != {"target", "next", "recovery"}
                    or blocked
                    or not recovery_ok(model, state, target, row["recovery"])
                    or not visit(row["next"], target, remaining - 1)
                ):
                    return False
            return True

        return visit(proof["root"], start, model["horizon"]) and visited == set(
            proof["nodes"]
        )
    except (ValueError, TypeError, KeyError, RecursionError, AttributeError):
        return False


def replay(model, witness):
    try:
        validate(model)
        path = witness["path"]
        if (
            type(path) is not list
            or not 1 <= len(path) <= model["horizon"] + 1
            or path[0] != model["initial"]
        ):
            return False
        prior = None
        for idx, state in enumerate(path):
            if prior is not None and state not in allowed(model, prior):
                return False
            problem = failure(model, prior, state)
            if idx < len(path) - 1:
                if problem:
                    return False
            elif problem is None or witness["failure"] != problem:
                return False
            else:
                expected = {"path": path, "failure": problem}
                if problem[2] == "ambiguous commit":
                    by_link = next(
                        results
                        for name, mode, _, results in executions(model, prior, state)
                        if [name, mode] == problem[:2]
                    )
                    expected["events"] = [
                        "receive",
                        "commit",
                        "interruption",
                        "retry",
                        "commit",
                    ]
                    expected["effects"] = [0, 1, 1, 1, by_link[True]["retry"]]
                elif problem[2] == "stale unblock":
                    expected.update(interpret_stale_unblock())
                return canonical(witness) == canonical(expected)
            prior = state
    except (ValueError, TypeError, KeyError, RecursionError):
        return False
    return False


def interpret_stale_unblock():
    """Interpret the declared receive-ID reuse race and derive its effect trace."""
    current = None
    queued = None
    events = []
    effects = []
    committed = 0
    for event, request in (
        ("receive", "A"),
        ("queue", "A"),
        ("reply", "A"),
        ("receive", "B"),
        ("deliver", "A"),
        ("terminate", "B"),
    ):
        if event == "receive":
            assert current is None
            current = request
            label = f"receive request {request} (rcvid 42)"
        elif event == "queue":
            assert current == request
            queued = request
            label = f"queue unblock for {request}"
        elif event == "reply":
            assert current == request
            committed += 1
            current = None
            label = f"reply to {request}"
        elif event == "deliver":
            assert queued == request and current != request
            label = f"deliver stale unblock for {request}"
        else:
            assert current == request and queued != request
            label = f"terminate {request} before handling it"
            current = None
        events.append(label)
        effects.append(committed)
    return dict(events=events, effects=effects)

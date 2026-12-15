"""Independent proof interpreter. Shares schema and serialization only."""

from .core import validate, digest, canonical


def compatible(m, c, s):
    if "signal" not in m:
        return True
    rows = [{k: v for k, v in r.items() if k != "sha256"} for r in m["signal"]]
    return rows[c] == rows[s]


def check_loss(m, cert):
    """Validate a blocking stage for every possible first move without invoking search."""
    try:
        validate(m)
        if (
            set(cert) != {"schema", "digest", "orders"}
            or cert["schema"] != "loss/1"
            or cert["digest"] != digest(m)
        ):
            return False
        if type(cert["orders"]) != list or len(cert["orders"]) != 2:
            return False
        start = 2 if m["reverse"] else 1
        goal = 3 - start
        for k, entry in enumerate(cert["orders"]):
            if (
                set(entry) != {"path", "order", "stage", "reason"}
                or entry["order"] != ("client", "server")[k]
            ):
                return False
            mid = [start, goal] if k else [goal, start]
            path = [[start, start], mid, [goal, goal]]
            if canonical(path) != canonical(entry["path"]):
                return False
            reason = entry["reason"]
            stage = entry["stage"]
            if type(stage) != int or not 0 <= stage <= 3:
                return False
            enabled = m[("allowC", "allowS")[k]]
            if not enabled or m["horizon"] < 5:
                if stage or reason != ("horizon" if enabled else "excluded"):
                    return False
                continue
            if not stage:
                return False
            i, j = path[stage - 1]
            x, y = m["clients"][i - 1], m["servers"][j - 1]
            if reason == "wire":
                if x["wire"] == y["wire"]:
                    return False
            elif reason == "contract":
                if (
                    compatible(m, i - 1, j - 1)
                    and x["unit"] == y["unit"]
                    and x["max"] <= y["max"]
                ):
                    return False
            elif reason == "handover":
                if m["observe"] or "transfer" not in m or stage != 3 - k:
                    return False
                prior = m["servers"][start - 1]
                if (
                    m["transfer"]
                    and prior["durable"]
                    and prior["attempt"] == y["attempt"]
                ):
                    return False
            elif reason == "ambiguous retry":
                if m["observe"] or (y["durable"] and not (x["fresh"] and y["attempt"])):
                    return False
            else:
                return False
        return True
    except (TypeError, ValueError, KeyError, RecursionError):
        return False


def check(m, cert):
    if isinstance(cert, dict) and cert.get("schema") == "loss/1":
        return check_loss(m, cert)
    try:
        validate(m)
        if (
            set(cert) != {"schema", "digest", "root"}
            or cert["schema"] != "policy/1"
            or cert["digest"] != digest(m)
        ):
            return False
        n = cert["root"]
        c = s = int(m["reverse"])
        prior = s
        for step in range(3):
            if m["horizon"] < 2 * step + 1 or canonical(n["pair"]) != canonical(
                [c + 1, s + 1]
            ):
                return False
            x, y = m["clients"][c], m["servers"][s]
            if (
                not compatible(m, c, s)
                or (x["unit"], x["wire"]) != (y["unit"], y["wire"])
                or x["max"] > y["max"]
            ):
                return False
            incoming = "transfer" in m and prior != s
            if incoming and canonical(n["pendingFrom"]) != canonical(prior + 1):
                return False
            groups = {}
            for done in [0, 1]:
                obs = (
                    ("committed" if done else "absent") if m["observe"] else "ambiguous"
                )
                groups.setdefault(obs, []).append(done)
            if set(n["observations"]) != set(groups):
                return False
            for key, states in groups.items():
                row = n["observations"][key]
                if set(row) != {"action", "worlds"} or canonical(
                    row["worlds"]
                ) != canonical(states):
                    return False
                if 0 in states and row["action"] != "retry":
                    return False
                if 1 in states and row["action"] != "skip":
                    if (
                        row["action"] != "retry"
                        or not y["durable"]
                        or (
                            incoming
                            and not (
                                m["transfer"]
                                and m["servers"][prior]["durable"]
                                and m["servers"][prior]["attempt"] == y["attempt"]
                            )
                        )
                        or (x["fresh"] and y["attempt"])
                    ):
                        return False
            if set(n) != {"pair", "observations", "move"} | (
                {"pendingFrom"} if incoming else set()
            ) | ({"next"} if step < 2 else set()):
                return False
            prior = s
            move = n["move"]
            if step == 2:
                return move == "finish" and c == s == 1 - int(m["reverse"])
            if move == "client" and (step or m["allowC"]):
                c = 1 - c
            elif move == "server" and (step or m["allowS"]):
                s = 1 - s
            else:
                return False
            n = n["next"]
    except (ValueError, KeyError, TypeError, RecursionError):
        return False


def replay(m, w):
    try:
        validate(m)
        i, j = w["pair"]
        if (
            type(i) is not int
            or type(j) is not int
            or i not in (1, 2)
            or j not in (1, 2)
        ):
            return False
        old = 1 + int(m["reverse"])
        if (i, j) != (old, old) and not (
            (i != old and m["allowC"]) or (j != old and m["allowS"])
        ):
            return False
        x, y = m["clients"][i - 1], m["servers"][j - 1]
        if (
            not compatible(m, i - 1, j - 1)
            or x["wire"] != y["wire"]
            or x["unit"] != y["unit"]
            or x["max"] > y["max"]
        ):
            return False
        pending = w.get("property") == "pending effect survives server replacement"
        if pending:
            if (
                "transfer" not in m
                or j == old
                or not m["allowS" if i == old else "allowC"]
            ):
                return False
            previous = m["servers"][old - 1]
            if (
                m["transfer"]
                and previous["durable"]
                and previous["attempt"] == y["attempt"]
            ):
                return False
            for k in (old, i):
                client = m["clients"][k - 1]
                if (
                    not compatible(m, k - 1, old - 1)
                    or client["wire"] != previous["wire"]
                    or client["max"] > previous["max"]
                    or client["unit"] != previous["unit"]
                ):
                    return False
        if set(w) != {"pair", "request", "property", "events"}:
            return False
        if type(w["request"]) is not int or w["request"] != 42:
            return False
        if not pending and w["property"] != "exactly one effect under blind retry":
            return False
        events = w["events"]
        if type(events) is not list or len(events) != (5 if pending else 4):
            return False
        receiver = previous if pending else y
        records = set()
        count = 0
        for position, event in enumerate(events):
            if type(event) is not list or len(event) != 2 or type(event[1]) is not int:
                return False
            action, claimed = event
            if position == 0 and action == "receive 100":
                pass
            elif position == 1 and action == "commit":
                records.add(100 if receiver["attempt"] else 42)
                count += 1
            elif position == 2 and action == "interrupt before reply":
                if not receiver["durable"]:
                    records.clear()
            elif pending and position == 3 and action == f"replace S{old} with S{j}":
                if not m["transfer"] or receiver["attempt"] != y["attempt"]:
                    records.clear()
            elif position == len(events) - 1:
                attempt = 100 + int(x["fresh"])
                if action != f"retry {attempt}":
                    return False
                key = attempt if y["attempt"] else 42
                count += key not in records
            else:
                return False
            if claimed != count:
                return False
        return count == 2
    except (KeyError, TypeError, ValueError, RecursionError, AttributeError):
        return False

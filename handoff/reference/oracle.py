"""Small synthetic independent reference oracle, not QNX code or Concord's production engine."""
from itertools import product


def retry_effect(client: int, server: int, first_committed: bool, reply_lost: bool) -> int:
    if client not in (1, 2) or server not in (1, 2):
        raise ValueError("unsupported version")
    seen = set()
    def commit(logical_id, attempt_id):
        key = logical_id if server == 1 else attempt_id
        seen.add(key)
    if first_committed:
        commit(42, 100)
    # A failed first attempt in this model is retryable; a lost reply is ambiguous.
    if reply_lost or not first_committed:
        commit(42, 101 if client == 1 else 100)
    return len(seen)


def safe_pair(client: int, server: int) -> bool:
    return all(retry_effect(client, server, c, lost) == 1
               for c, lost in product((False, True), repeat=2))


def safe_upgrade_orders():
    return [order for order, path in [("client-first", [(1,1),(2,1),(2,2)]),
                                       ("server-first", [(1,1),(1,2),(2,2)])]
            if all(safe_pair(*pair) for pair in path)]


def safe_unknown_outcome_strategy(policy: dict[bool, str]) -> bool:
    # Observation exposes whether effect committed; retry adds one; skip adds zero.
    # This is an explicit hypothetical observation, not an OS guarantee.
    if set(policy) != {False, True} or any(a not in {"retry", "skip"} for a in policy.values()):
        return False
    return all(int(committed) + int(policy[committed] == "retry") == 1
               for committed in (False, True))

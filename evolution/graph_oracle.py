"""Small reference enumerator. No imports from the production engine.

Enumerates whole schedules without memoization and spells out the effect
count, observation assignments, and structural constraints separately.
Runs only against small frozen cases.
"""

import itertools


def observation_survives(worlds):
    observations = sorted({observation for observation, _, _ in worlds}, key=str)
    for choices in itertools.product(("retry", "skip"), repeat=len(observations)):
        plan = dict(zip(observations, choices))
        if all(
            count + int(plan[observation] == "retry" and not duplicate_suppressed) == 1
            for observation, count, duplicate_suppressed in worlds
        ):
            return True
    return False


def check_pair(model, current, prior=None, checks=("wire", "semantic", "lifecycle")):
    for link in model["links"]:
        client, server = link["client"], link["server"]
        before = prior or current
        incoming = (
            prior
            and link.get("pending", True)
            and (before[client], before[server]) != (current[client], current[server])
        )
        accept = link["accepts"][current[server]]
        worlds = []
        for pending in (False, True) if incoming else (False,):
            offer = link["offers"][(before if pending else current)[client]]
            if "wire" in checks and offer["wire"] != accept["wire"]:
                return False
            if "semantic" in checks and (
                offer["unit"] != accept["unit"]
                or offer["min"] < accept["min"]
                or offer["max"] > accept["max"]
            ):
                return False
            if "lifecycle" not in checks:
                continue
            fresh = link["offers"][current[client]]["fresh"]
            recognized = accept["durable"] and (accept["key"] == "logical" or not fresh)
            if pending and before[server] != current[server]:
                outgoing = link["accepts"][before[server]]
                recognized &= link["transfer"] and outgoing["durable"]
                recognized &= outgoing["key"] == accept["key"]
            worlds.extend(
                (
                    (pending, count if link["observe"] else None),
                    count,
                    recognized and count == 1,
                )
                for count in (0, 1)
            )
        if worlds and not observation_survives(worlds):
            return False
    return True


def oracle(model, steps, checks=("wire", "semantic", "lifecycle")):
    def enumerate_paths(state, prior, depth):
        if not check_pair(model, state, prior, checks):
            return False
        if state == model["goal"]:
            return True
        if depth == steps:
            return False
        for component, transitions in model["moves"].items():
            for source, target in transitions:
                if state[component] == source and enumerate_paths(
                    dict(state, **{component: target}), state, depth + 1
                ):
                    return True
        return False

    return enumerate_paths(model["initial"], None, 0)

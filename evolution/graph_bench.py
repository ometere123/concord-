"""Differential and ablation harness for the bounded graph model."""

from copy import deepcopy
from itertools import product
from pathlib import Path
import json
import random
from time import perf_counter

from .core import canonical
from .graph import solve
from .graphcheck import check, replay
from .graph_oracle import check_pair, oracle


ROOT = Path("evidence/graph")
BASELINES = {
    "representation": ("wire",),
    "semantics": ("semantic",),
    "lifecycle": ("lifecycle",),
    "version": (),
}


def model_at(name):
    return json.loads((ROOT / f"{name}.json").read_text())


def analyze_case(model, expected=None):
    result = solve(model)
    reference = "PASS" if oracle(model, model["horizon"]) else "NO_STRATEGY"
    if expected is not None:
        assert reference == expected, (expected, reference)
    assert result["status"] == reference, result
    assert check(model, result["certificate"] or result["loss"])
    if result["witness"]:
        assert replay(model, result["witness"])
    return result


def frozen_cases():
    rows = {}
    for name, expected in model_at("expected").items():
        model = model_at(name)
        result = analyze_case(model, expected)
        initial, goal = model["initial"], model["goal"]
        baseline = {
            label: oracle(model, model["horizon"], domains)
            for label, domains in BASELINES.items()
        }
        baseline["endpoints"] = check_pair(model, initial) and check_pair(model, goal)
        baseline["stationary_pairs"] = all(
            check_pair(model, dict(zip(model["components"], assignment)))
            for assignment in product(*model["components"].values())
        )
        rows[name] = {
            "verdict": result["status"],
            "witness": result["witness"],
            "stats": result["stats"],
            "baseline_accepts": baseline,
        }
    return rows


def mutations():
    base = model_at("observed-recovery")
    edits = (
        ("lost_observation", "edge", "observe", False),
        ("disabled_transfer", "edge", "transfer", False),
        ("wire_width", "receiver", "wire", "u16le"),
        ("value_range", "receiver", "max", 5),
        ("value_unit", "receiver", "unit", "rpm"),
        ("forgotten_record", "receiver", "durable", False),
        ("new_attempt", "sender", "fresh", True),
        ("changed_key", "receiver", "key", "attempt"),
    )
    counts = {}
    for name, scope, key, value in edits:
        tally = counts[name] = {"compared": 0, "changed_verdict": 0}
        for index, version in product((0, 1), ("1", "2")):
            model = deepcopy(base)
            model["horizon"] = 4
            target = model["links"][index]
            if scope in ("receiver", "sender"):
                target = target["accepts" if scope == "receiver" else "offers"][version]
            elif version == "2":
                continue
            if target[key] == value:
                continue
            target[key] = value
            tally["compared"] += 1
            tally["changed_verdict"] += analyze_case(model)["status"] != "PASS"
    return counts


def seeded_properties():
    rng = random.Random(3187)
    base = model_at("observed-recovery")
    result = {"cases": 0, "tamper_rejected": 0, "witness_tamper_rejected": 0}
    for _ in range(64):
        model = deepcopy(base)
        model["horizon"] = rng.randrange(2, 5)
        for link in model["links"]:
            link.update(
                observe=rng.choice((True, False)), transfer=rng.choice((True, False))
            )
            link["pending"] = rng.choice((True, False))
            for sender in link["offers"].values():
                sender["fresh"] = rng.choice((True, False))
            for receiver in link["accepts"].values():
                receiver["durable"] = rng.choice((True, False))
                receiver["key"] = rng.choice(("attempt", "logical"))
        one = analyze_case(model)
        result["cases"] += 1
        # Renaming display order of components must not change the verdict.
        reordered = deepcopy(model)
        reordered["components"] = dict(reversed(tuple(model["components"].items())))
        assert solve(reordered)["status"] == one["status"]
        proof = one["certificate"] or one["loss"]
        copies = [dict(proof, digest="bad")]
        if proof["root"] is not None:
            altered = deepcopy(proof)
            altered["nodes"][altered["root"]]["remaining"] = -1
            copies.append(altered)
        for forged in copies:
            assert not check(model, forged)
            result["tamper_rejected"] += 1
        if one["witness"]:
            forged = dict(one["witness"], path=[])
            assert not replay(model, forged)
            result["witness_tamper_rejected"] += 1
    return result


def scale():
    base = model_at("observed-recovery")
    rows = []
    for size in (3, 5, 8, 10, 11):
        model = deepcopy(base)
        template = deepcopy(base["links"][0])
        for i in range(3, size):
            name = f"extra{i}"
            model["components"][name] = ["1", "2"]
            model["moves"][name] = [["1", "2"]]
            model["initial"][name] = "1"
            model["goal"][name] = "2"
            model["links"].append(
                dict(template, id=name, client=name, server="gateway")
            )
        for horizon in (size, size - 1):
            model["horizon"] = horizon
            start = perf_counter()
            result = solve(model)
            elapsed = perf_counter() - start
            proof = result.get("certificate") or result.get("loss")
            check_elapsed = None
            if proof:
                check_start = perf_counter()
                assert check(model, proof)
                check_elapsed = round(perf_counter() - check_start, 6)
                assert result["status"] == (
                    "PASS" if horizon == size else "NO_STRATEGY"
                )
            else:
                assert result["status"] == "UNKNOWN" and size == 11 and horizon == 10

            rows.append(
                dict(
                    components=size,
                    horizon=horizon,
                    status=result["status"],
                    seconds=round(elapsed, 6),
                    checker_seconds=check_elapsed,
                    proof_bytes=len(canonical(proof).encode()) if proof else None,
                    proof_schema=proof["schema"] if proof else None,
                    stats=result.get("stats"),
                    reason=result.get("reason"),
                )
            )
    return rows


if __name__ == "__main__":
    print(
        json.dumps(
            dict(
                frozen=frozen_cases(),
                mutations=mutations(),
                properties=seeded_properties(),
                scaling=scale(),
            ),
            indent=2,
        )
    )

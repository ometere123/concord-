from .core import solve
from .check import check, replay
from pathlib import Path
import json, time
from collections import Counter

m = json.loads(Path("evolution/sample.json").read_text())
counts = Counter()
start = time.perf_counter()
with open("evidence/results.jsonl", "w") as out:
    for idx, line in enumerate(open("evidence/frozen.jsonl")):
        bits, expected = json.loads(line)
        for k in (0, 1):
            m["clients"][k]["fresh"] = bits[k]
            m["servers"][k].update(attempt=bits[k + 2], durable=bits[k + 4])
        m.update(zip(["observe", "reverse", "allowC", "allowS"], bits[6:10]))
        m["horizon"] = 5 if bits[-1] else 4
        r = solve(m)
        win = r["status"] == "PASS"
        assert (
            win == expected["robust"]
            and (r["pairs"][1]["retryEffects"] == 2) == expected["retryFails"]
        )
        assert win == any(t["reason"] == "robust" for t in r["orders"])
        if not win:
            assert check(m, r["loss"])
        if win:
            assert check(m, r["certificate"])
        if r["witness"]:
            assert replay(m, r["witness"])
        joint = all(r["pairs"][i]["retryEffects"] == 1 for i in (0, 3)) and bool(
            r["witness"]
        )
        counts[r["status"]] += 1
        counts["joint"] += joint
        counts["endpoint_false_accept"] += expected["endpoints"] and not win
        print(json.dumps([idx, r["status"], joint, r["digest"]]), file=out)
print(counts, time.perf_counter() - start)
held = Counter()
for row in open("evidence/heldout.jsonl"):
    bits, expected = json.loads(row)
    m.update(
        transfer=bits[4],
        observe=bits[5],
        reverse=bits[6],
        allowC=True,
        allowS=True,
        horizon=5,
    )
    for k in range(2):
        m["clients"][k]["fresh"] = bits[k]
        m["servers"][k].update(attempt=bits[k + 2], durable=True)
    r = solve(m)
    assert (r["status"] == "PASS") == expected
    assert expected == any(t["reason"] == "robust" for t in r["orders"])
    if not expected:
        assert check(m, r["loss"])
    if expected:
        assert check(m, r["certificate"])
    if r["witness"]:
        assert replay(m, r["witness"])
    held[r["status"]] += 1
    held["handover_only"] += bool(r["witness"]) and all(
        p["retryEffects"] == 1 for p in r["pairs"]
    )
print(held)

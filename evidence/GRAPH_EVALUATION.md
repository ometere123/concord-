# Graph synthesis evaluation

Run `sha256sum -c evidence/graph.freeze` and `python -m evolution.graph_bench`. The seven original models and independent reference enumerator were frozen at commit 42c9098 before integrating this benchmark. A supplemental ordering control was added later with its independently specified expected verdict. `graph-results.json` contains the verdicts, replayed witnesses, ablations and tagged scale runs. The benchmark verifies every frozen and generated verdict against a full schedule enumerator and checks each emitted proof through the independent checker. The reference implementation enumerates every available path without memoization and evaluates assigned recovery choices over commit worlds. It is independent Python, with no Z3 dependency.

## Mixed releases

| Case | Complete endpoints | Wire only | Semantics only | Lifecycle only | Version only | Unified |
| --- | --- | --- | --- | --- | --- | --- |
| Drained key change | Pass | Pass | Pass | Pass | Pass | Pass with rejected mixed move |
| Key change with pending requests | Pass | Pass | Pass | No strategy | Pass | No strategy |
| Lost operation record | Pass | Pass | Pass | No strategy | Pass | No strategy |
| Observed recovery | Pass | Pass | Pass | Pass | Pass | Pass |
| Bridge version | Pass | Pass | Pass | Pass | Pass | Pass |
| Rollback of drained key change | Pass | Pass | Pass | Pass | Pass | Pass with rejected mixed move |
| Conflicting release constraints | Pass | Pass | Pass | Pass | Pass | No strategy |
| Wire control | Fail | No strategy | Pass | Pass | Pass | No strategy |

The drained model has two links across three components. A sensor increments through the gateway and the gateway sends an actuation to the actuator. Changing a receiver first permits a mixed pair in which a retry changes the attempt ID and bypasses the new key. The winning upgrade changes each sender before its receiver under the declared drain assumption. Rollback reverses this ordering where the same key compatibility warrants it. The policy and losing trial are both checked. This fixture declares a drain, with no validation of a production drain implementation.

The record-loss fixture uses the same request identifiers at both versions and retains effects while losing the pending operation record. Every stationary pair passes. Interruption across the actuator move permits a duplicate. Observing whether the operation committed allows recovery to branch by outcome. The graph model includes operation labels for increment and actuation, with the same exactly-once effect-count invariant. These examples do not model the physical meanings of either effect.

The lifecycle ablation enables the full mixed and pending model while ignoring wire and semantic contracts. It detects both lifecycle mechanisms on their own. The composed verifier is needed to require structural constraints and recovery simultaneously. The endpoint and stationary lifecycle controls deliberately restrict their scope. They expose the distinction between steady compatibility and transition compatibility.

The conflicting-order case adds a wider command range at both new versions. Semantics alone allows an actuator-first order because the new sender needs the wider receiver. Interruption recovery alone allows a gateway-first order because an old sender generates a fresh retry ID the new receiver cannot recognize. Every single-dimension baseline finds a path, while no common path satisfies both. Both endpoints pass. The search emits a witness and a checked loss proof.

## Counts and limits

Eight frozen fixtures and 64 seeded small graph variations agreed completely with the independent enumerator. Another 26 single edits were checked across eight operators. Eighteen changed the verdict. The eight unchanged verdicts reflect redundant constraints or recovery that remains valid under the mutation. The generated suite rejected 85 corrupt proofs and 51 corrupt witnesses. These generated rows overlap in structure and are not independently authored scenarios. No false accepts, false rejects or unknowns arose in these three differential sets.

The scale probe checks a fixed minimum move count at 3, 5, 8, 10 and 11 components. Every component needs one successful move. All five sufficient-budget cases produced checked policies. Subtracting one move produced checked losses through 10 components. The 11-component loss reached the 1,024-state exploration limit and returned UNKNOWN. The compact reachable-state format avoids repeating transition classifications, states and recovery choices for each edge. It replaces the large loss proof that exceeded the 64 KiB ceiling at eight components. The verifier independently enumerates legal safe successors and requires exact reachable-set closure without a goal. Measurements report serialized bytes, search time and checker time from a single Cloud host run.

Legacy oracle evidence remains in `frozen.jsonl`, `heldout.jsonl` and `REPORT.md`. These graph fixtures are synthetic. They establish neither production defect discovery nor validation of proprietary QNX ABI behavior.

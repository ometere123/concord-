# 08 | Competitor-driven metamorphosis

Do not build a feature collage. Use competitors to expose weaknesses; prioritize a single higher-level question: can QNX-targeted components evolve under mixed versions, pending operations and uncertainty without violating declared contracts, and can the strategy be independently checked? Public descriptions are not independent reproduction. The official gallery may not be complete; recheck before submission. No guaranteed win or novelty claim.

| Competitor | Lesson | Required Concord response |
|---|---|---|
| Blueprint | Architecture contracts + native conformance and security | Treat permitted edges and contracts as constraints that must survive release transitions; do not rebuild runtime tracer. |
| CONTINUUM | Partial observability, recovery plans, proof/checking | Do not claim belief-state planning as novel; couple compatible release transitions to interface facts, mixed versions and uncertain effects. Check all branches. |
| Genesis RT | Structured model, contract change and native code | Source-grounded extraction from existing independently versioned components; avoid generic generator. |
| VssWarden | QPP constraints and actuation ownership | Preserve supported signal/ownership assumptions during transitions; do not duplicate runtime enforcement. |
| SameStop | Reproduction and independent oracle | Produce minimal, replayable interaction witnesses and preserve invalid/failed runs. |
| qshim | Fault injection/record and replay | Generate event sequences rather than imitate a runtime proxy; optionally export compatible test artifacts if documented. |
| QX-PROBE, ResFuzz | Native protocol misuse / input coverage | Host-grounded source facts and lifecycle constraints; joint failures, not generic lint. |
| QNX Porter, QNX MCP | Developer distribution and automation | Clean reusable CLI/SDK and CI, optional MCP only after core gates. |
| Trace tools/resmgr-kit | Usable evidence and reproducible examples | Source-linked evidence and fixtures, not another trace viewer or generator. |

## Research obligations
Audit publicly available docs/repos and declared evidence; verify URLs, commit hashes, licenses, capabilities and limitations. Record missing sources and not-established features. Don't assert competitor lacks features merely because not found. Investigate academic/industrial prior art: assume-guarantee contracts, interface automata, compositional model checking, ABI tools (libabigail/abi-compliance-checker), VSS diff, update orchestration (AUTOSAR UCM/Uptane), protocol versioning, belief-state planning and proof-carrying systems. Existing methods may solve pieces; identify precise new value in QNX-specific composition and executable evidence. If no differentiation emerges, narrow/reinvent. Judge score estimates are not evidence; no fake numerical superiority. Compare mechanisms and scope, and run licensed comparable baselines only when feasible. Cite actual sources and distinguish source claims from executed results.

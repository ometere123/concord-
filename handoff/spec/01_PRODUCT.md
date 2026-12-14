# 01 | Product definition

## Positioning
Concord is a proof-carrying software evolution engine for QNX 8.0. Its subject is the transition between independently valid releases: can interacting components change while preserving their declared guarantees, despite version skew, interruptions, retries, and incomplete knowledge? If yes, synthesize a compatible deployment strategy; if not, produce a reproducible counterexample or explain why the supplied action library cannot establish a safe strategy. Never claim functional safety certification.

Target users: QNX resource-manager authors, software integrators, QPP/VSS application authors, platform maintainers, CI/release engineers, and coding agents. A typical user is preparing a pull request that changes a message header, a handler or an interface assumption, and needs to know whether separately deployed consumers remain compatible. The integration problem is not invented by the demo: QNX's developer documentation describes unblock races and its QPP initiative addresses integration across data sources. Originality of our combined mechanism remains a hypothesis to validate.

## Single product thesis
Representation (Boundary), semantic assumptions (Handoff), execution/recovery (Aftermath), and evolution (Concord) are not separate products. They are predicates and transition rules over one typed interaction system. A deployment policy is the output, not four independent reports. All interfaces consume the same versioned IIR and verifier. No separate mocked UI logic.

## Minimum coherent release
- A portable verifier with strict typed inputs and explicit finite domains, deterministic transition exploration, observable-outcome strategy synthesis, replay, and an independent certificate checker.
- QNX-specific extraction from public permitted headers/handler patterns, devctl definitions, and QPP/VSS artifacts; unsupported patterns are explicit. A documented QNX IPC lifecycle model with source-grounded flags and abstraction boundaries.
- Analyze an existing/proposed release; compose interface facts, contracts and modeled behavior; inspect mixed-version configurations; find counterexamples; plan constrained transitions; check proof independently.
- CLI and importable SDK; static browser workbench executes the actual bounded core; CI gate and JSON/SARIF where justified; documentation, codelab and experimental package.
- At least one meaningful end-to-end real-artifact analysis with provenance, plus a cross-dimensional synthetic witness backed by actual executed host fixtures. Aim for five external projects if supported and lawful. Do not claim real defects from synthetic mutations.

## User journey
1. Create workspace, load examples or import supported artifacts/model files, select baseline and candidate version. Show input hash, provenance, target profile, supported vs unsupported facts.
2. Confirm missing declarations (units, logical request identity, effect rules, permitted operations, policy invariants). Never silently infer behavioral guarantees from names.
3. Inspect interaction graph and source locations, then choose declared properties and finite bounds. Launch verification in a worker, cancel safely, expose exact scope.
4. View result: PASS / FAIL / UNKNOWN with property-by-property applicability. Inspect counterexample timeline, concrete values, state and observation. For a compatible plan, inspect actions and branches, assumptions, coverage, certificate and checker result.
5. Export canonical model, report, certificate and replay fixture; use CLI in CI. Rerun against changed inputs; invalidate stale results by hash.

## Product decisions
Do not build a runtime monitor, generic LLM assistant, generic schema diff, ECU flashing tool, cybersecurity scanner, or competitor clone. No autonomous editing of production systems. Proposed adapters and migrations must be limited to a declared finite action library; generated source patches are optional and require review. No guarantee beyond documented model and supported properties. Do not present predicted or simulated outcomes as native execution. All high-level product language must follow the claim ladder (source fact → declared assumption → model result → host replay → optional native result).

## Release gates (must all pass)
G0 environment works without money or custom secrets; G1 upstream semantics and legal provenance established; G2 one coherent engine with demonstrable emergent failure; G3 independent checker rejects corrupt proof and incomplete action coverage; G4 meaningful external artifact integration and honest limitations; G5 browser/CLI parity; G6 reproducible clean install and security/UX; G7 submission package, correct links and verified deployment status. Failure of any gate blocks claims for that capability, not truthful reporting of partial work. Do not inflate scope when gates are failing.

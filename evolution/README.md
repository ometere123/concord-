# Concord · Software changes. Guarantees remain.

Concord searches for a bounded strategy for changing two components while preserving a declared exactly-once effect. It runs on the host or locally in a static browser. See [JUDGES](../JUDGES.md) for install, replay, SDK and a codelab.

```sh
python -m evolution.run evolution/sample.json
python -m unittest evolution.test_game
```

## Architecture and semantics

The CLI and worker both call run.analyze. Build time copies the same Python modules into the static site. A disposable Pyodide worker keeps execution off the UI thread and termination cancels it. The CLI additionally projects a named catalog leaf. No target ABI is inferred. check.py imports only schema validation and canonicalization primitives from core.py.

The concord/1 finite schema is enforced by core.validate. The two array positions denote versions 1 and 2. All inputs are declared unless independently extracted by the catalog adapter. Client and server share an endpoint and a positive increment with a single unsigned 16- or 32-bit little-endian payload, domain 1 through max (model limit 65535). Wire identifiers must agree. Equal units and client maximum no larger than the server maximum establish inclusion. Optional signal metadata adds exact path, kind, unit and datatype equality at each interaction. Its digest identifies the input file, not a signature. The imported file's source string is untrusted.

A state consists of the current pair, incoming server version, interrupted request and possible committed-effect count. Initially both versions are 1 (2 for reverse). One version changes per move and each changes once. allowC and allowS constrain the first move. A settled request leaves no unresolved state for the next independent operation. At each pair one fresh logical operation is interrupted before or after commit. Effects persist. The receiver deduplicates using logical ID 42 or attempt ID 100. A fresh retry uses attempt 101. A nondurable receiver forgets its record after interruption. With transfer present, the incoming operation can also be pending across a server replacement. The old record is usable only if transferred, durable and keyed identically. Both stationary and incoming cases must be safe. The model assumes successful completion of one retry, no concurrent clients and no second fault. The operation identity is local to each stage.

The controller observes either the set {0,1} or two singleton sets of possible effects. For each observation it chooses retry or skip uniformly. Skip preserves the count. Retry adds one unless the receiver recognizes the commit. Every outcome must end at one. All winning outcomes reconverge, so storing one suffix after the per-observation choices is exact for this model. Search tries both permitted move orders as needed. Three recoveries and two moves consume five decisions. A shorter horizon or no permitted order loses within bounds. A successful path through a single hidden world is insufficient.

PASS includes a policy/1 certificate with a SHA-256 binding to sorted compact ASCII JSON. The checker reconstructs three nodes, legal moves, observation coverage, safe actions and the terminal pair. Extra fields and cyclic links fail. NO_STRATEGY describes exhaustive bounded failure and carries no proof of impossibility outside the model. UNKNOWN covers malformed or unsupported declarations. A blind retry diagnostic is a separate per-pair query independent of the decision horizon. It can fail alongside a winning policy. Wire or contract failure makes retry inapplicable. The diagnostic does not prove that all prior stages were safe.

## Limits and security

Use trusted local paths for CLI files. JSON only, 64 KiB for CLI and browser uploads and 4 MB per CLI catalog. The CLI and browser worker both reject duplicate JSON keys before analysis. No uploaded script runs. Results stay in memory and reload clears the session. No telemetry, storage or backend. Run the static artifact over HTTP. The worker needs same-origin WASM. No guarantee for native layouts, devctl numbers, unblock races, target permissions, timing, concurrent clients, verified observation sensors or arbitrary C/C++. No automatic deployment or repair.

## Bounded loss proofs in 0.2

The report compares client-first and server-first paths. For NO_STRATEGY, loss/1 binds the model digest to both ordered paths and a blocking reason for each. Exclusion and horizon are stage zero. Other reasons refer to one of the three required version pairs. An indistinguishable absent effect rules out skip. A prior commit whose key cannot be recognized rules out retry. No other recovery action is in this library. This argument also covers a record lost during an incoming server change. The validator checks both paths and recomputes each cited obstruction. It rejects missing paths and unsupported reasons. These are proofs about a bounded game only.

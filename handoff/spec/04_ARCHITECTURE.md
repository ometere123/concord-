# 04 | Architecture and implementation

Use Python 3.12 (or available supported 3.x after preflight) for a portable pure-Python bounded core; Clang for optional source extraction; Z3 for optional CLI constraints and differential reference tests; Pytest, Hypothesis, Pydantic/JSON Schema, Typer; React, TypeScript, Vite, Web Worker and locally hosted Pyodide or a validated equivalent. Avoid coupling core model to native bindings. No backend. No paid AI inference. No login. IndexedDB optional for explicitly saved local workspaces. Prefer small dependencies; pin versions and hashes when feasible, record SBOM and licenses. Keep browser runtime lazy-loaded and cached; measure transfer size against Netlify quota.

## Repository layout
```
concord-/ (repo)
  AGENTS.md README.md LICENSE SECURITY.md CONTRIBUTING.md pyproject.toml
  concord/{model,adapters,extraction,verification,synthesis,certificates,replay,cli,sdk}/
  checker/ schemas/ fixtures/ upstream/ benchmarks/ experiments/ evidence/
  tests/ scripts/ docs/ codelab/ submission/ web/ .github/workflows/
  netlify.toml
```
Keep handoff in a separate directory. If repository already contains implementation, inspect and preserve it. One release source of truth; no unnecessary branch proliferation. Codex may create its ordinary review branch/PR if required, owner merges to main.

## Public interfaces (proposed; implement consistently)
`concord inspect ARTIFACT --adapter qpp|ipc|devctl --out facts.json`;
`concord compose MANIFEST --out model.json`;
`concord verify MODEL --query QUERY --out report.json`;
`concord plan MODEL --query QUERY --out certificate.json`;
`concord check MODEL CERTIFICATE`;
`concord replay MODEL WITNESS`;
`concord benchmark --suite SUITE --out evidence/`.
Use `--help`, explicit path handling and bounded defaults, machine-readable output, stdout/stderr separation. Suggested exit codes 0 PASS, 1 FAIL, 2 UNKNOWN, 3 invalid input/tool error; plan NO_STRATEGY within bounds nonzero; checker invalid certificate nonzero. Document exact implemented names. SDK provides equivalent pure functions accepting validated model, query, bounds and cancellation; expose reports, certificates and witnesses as typed serializable objects. No process-global mutable solver state. CI runs CLI against a checked-in fixture and checks proof; optional SARIF maps grounded source locations only. Install from local wheel or repository with documented commands, no mandatory registry publishing.

## Browser integration
Prove the worker runs the same source package before completing UI. Build Python wheel without native dependencies in core; copy wheel and pinned browser runtime to `web/public/runtime/` during reproducible build. If Pyodide build unsupported or too large, choose another genuine shared portable implementation early; don't reimplement weaker JS demo and claim parity. Browser import supports declarative model and bounded text/manifest formats; CLI handles Clang AST and optional Z3. Mark unavailable browser capabilities honestly. Use worker typed message protocol run-id, request, progress counters, result/error/cancel; discard stale run results. Worker termination is UNKNOWN. Compare canonical JSON outputs from CLI and browser for every common fixture (ignore only nondeterministic metadata). Self-host assets; no external service or telemetry required. Limit file size, steps, horizon, states and wall time, allow cancellation; store only user-approved local workspace data; provide clear/reset/export.

## Build lifecycle
Preflight actual network, tool versions, permissions and resource caps. Install free dependencies via reviewed setup. Freeze lockfiles. First implement core and checker, then adapters, then evaluation, then UI. Test each gate independently. Run Python lint/types/tests, npm ci/build/test, browser E2E with Playwright, production static serve and clean clone reproducibility. Record exact commands and exit statuses. GitHub Actions checks PRs/pushes with least privilege, no custom secret; pin action revisions at implementation. Netlify builds only from intended production branch; check previews and local built output first. GitHub Pages not used.

# Concord | Autonomous engineering handoff

**Software changes. Guarantees remain.**

Version: 1.0 — 15 December 2026 (WAT). Target: QNX Global Hackathon, Developer Tooling & Host Tools.

This is a build specification and executable reference-case package, NOT a completed Concord product or evidence of native QNX execution. It consolidates the entire product direction, competitor-derived lessons, formal verification requirements, UI references, cloud-only workflow and Netlify deployment. The coding agent must implement, test and release the actual product.

## Start here
1. Create or open `ometere123/concord-`. A public repo is required for submission; use an authorized GitHub connection. Do not overwrite existing work.
2. Extract this handoff into the repository (for example under `handoff/`). If using an agent that cannot read chat attachments, commit these documents into the repo through GitHub's browser upload or another authorized mechanism. No local dev machine required.
3. Connect the repo to Codex Cloud; permit read access to the public research sources and dependency registries. Reference repositories are read-only. Use the standalone `CODEX_MASTER_PROMPT.md` as the task. Claude Code is an optional alternate executor, not a dependency.
4. Keep application secrets and environment variables empty. The core is local/host-side and the browser is static. Do not install QNX SDK as a prerequisite.
5. When verified, connect the repo to Netlify via its GitHub integration, on the free plan. Do not deploy every intermediate commit. Review/merge/publish and upload the video or submit via Devpost only with authorized account access.

## Contents
- `CODEX_MASTER_PROMPT.md`: self-contained execution directive.
- `spec/01_PRODUCT.md`: product definition, scope, workflows, requirements.
- `spec/02_FORMAL_MODEL.md`: precise semantics, synthesis and certificates.
- `spec/03_QNX_INTEGRATION.md`: adapters, provenance, constraints, security.
- `spec/04_ARCHITECTURE.md`: package structure, APIs, CLI, browser parity, execution.
- `spec/05_EVALUATION.md`: proof gates, baselines, experiments, acceptance criteria.
- `spec/06_UI_UX.md`: original UI design and references, route-by-route requirements.
- `spec/07_CLOUD_RELEASE.md`: zero-cost setup, Netlify, CI, delivery.
- `spec/08_COMPETITIVE_STRATEGY.md`: research questions and competitor-derived improvements.
- `spec/09_SUBMISSION.md`: submission deliverables, claims and media.
- `spec/10_SOURCES.md`: source links and research status.
- `reference/`: small executable, synthetic independent seed oracle and cases, not the production engine.
- `config/`: candidate Netlify and CI configuration examples; adapt and validate.
- `templates/`: tracking and evidence templates.

## Validate the seed oracle
From this folder, run `python3 -m unittest discover -s reference -p 'test_*.py' -v`. No third-party dependencies are required. This illustrates one cross-version retry hazard and the difference between an action sequence and a strategy under partial observation. It is deliberately small, and the actual implementation must not use it as its only oracle or claim native execution. The benchmark cases are synthetic, explicitly specified, and do not assert that a real QNX project has this defect.

## Non-negotiable
A genuine host-based QNX tool, one shared verification kernel, no paid services, no VPS, no physical devices, no secrets, no artificial evidence, no unsupported safety claims. The goal is a useful engineering product rather than an inflated feature inventory. A strong conditional claim with independently replayable evidence is better than an unsupported universal guarantee.

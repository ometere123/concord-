# Concord 0.3 acceptance audit

The handoff gates and escalation criteria are tracked below. The earlier independent assessment was supplied as a score and a list of findings in the escalation. No separate assessment document was available for comparison.

| Requirement | Implementation and reproduction | Observed result and limit |
| --- | --- | --- |
| Repository and spending | `scripts/push-main.sh`, `git ls-remote --heads origin` | The push guard checks both remote URLs and main. No added spend or secrets. |
| General transition search | `evolution/graph.py`, `python -m unittest evolution.test_graph` | Finite graph search, memoization, explicit reversible edges and exhaustion bounds verified. One component moves at a time. Recovery settles before another move. |
| Boundary and handoff | `evolution/GRAPH.md`, `python -m evolution.graph_bench` | Exact declared wire equality, interval inclusion, units and permitted pairs. Native layouts and generic predicates remain unsupported. |
| Aftermath and synthesis | `evidence/graph/{drained-key-change,incompatible-order,record-loss}.json` | Checked policy and reachable duplicate in one case. Checked losses in two cases. One interruption and one conditional recovery per operation. |
| Independent checking | `evolution/graphcheck.py`, graph benchmark | Checked winning and losing results and independently replayed witnesses. Corrupted proofs and event records rejected. |
| Input correctness | `evolution/run.py`, `python -m unittest evolution.test_entrypoints` | Shared strict JSON parser, input cap, duplicate and nonfinite rejection. A checker or replay failure yields UNKNOWN. |
| QNX extraction and reference comparisons | `evolution/qnx.py`, `python -m unittest evolution.test_qnx`, QNX evidence | Source inventories and pinned QPP/VSS metadata. Unsupported C layouts and pulse semantics remain UNKNOWN. |
| Evaluation | `evidence/GRAPH_EVALUATION.md`, `python -m evolution.graph_bench` | Eight frozen graph fixtures, 64 seeded comparisons, 26 mutations. 2,176 legacy rows preserved. Large losing proof can exceed the cap and return UNKNOWN. |
| Product workflows | Workbench, `python -m evolution.browser_test` and `PYTHONPATH=. python web/graph_browser_test.py` | Responsive browser execution of the shared Python engine, editor, graph, evidence and proof import. Source code extraction uses the host CLI. |
| CI and package | `.github/workflows/concord.yml`, `python -m pip wheel --no-deps .` | Host verification workflow and dependency-pinned static build. See Actions for hosted conclusions. |
| Release and deployment | `netlify.toml`, `node web/verify-source.test.mjs` | Build and source guard checked independently of Netlify. Cloud CONNECT returns 403 for the dashboard and online deployment remains pending. |
| Rules and native claims | `evidence/SOURCES.md` and source register | Cloud CONNECT returns 403 for official rules and QNX documentation. No native result. |
| Competitive work | `evidence/COMPETITORS.md` | Pinned source review with 13 CONTINUUM and nine PulseGuard host checks reproduced. No ranking or superiority score. |
| Judging and media | `JUDGES.md`, `media/SUBMISSION.md`, `media/capture_graph.py` | Reproduction guide and submission draft. Public video and Devpost entry require owner account access. |

## Remaining criteria

- The browser edits components, versions, directed moves, allowed pair tables and endpoint contracts. It inspects a synthesized policy and rejected transitions. Exhaustive enumeration of all alternative winning policies is outside this release.
- The IPC and resource manager adapter inventories real calls with source locations. It cannot infer target ABI, numeric devctl values or QNX pulse ordering from lexical patterns. The QPP octet actuator rule is the narrower source-to-constraint integration.
- Multiple source projects were inspected. One genuine QPP pair enters unified policy checking and the pinned VSS pair enters a declaration diff. Native runtime labels and results remain unavailable.
- The independent finite oracle supplies solver differential evidence. The scale probe is a small workload. It does not estimate industrial state-space performance. The search returns UNKNOWN at its explicit resource caps.
- Hosted CI is separate from Netlify account authorization. In Netlify, import the public GitHub repository `ometere123/concord-`, select production `main` and retain the root configuration. Verify the account is on an eligible free plan with sufficient credits before the first production deploy. Verify direct workbench routes and same-origin WASM on the resulting public URL.
- The authoring and evidence gaps limit the scope of any judging assessment. The defining experimental result is the conflicting-order case, supported by an independent reference search and checked loss proof.

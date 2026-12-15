# Concord 0.4 verification and scope

| Workstream | Reproduction | Scope |
| --- | --- | --- |
| IPC lifecycle | `python -m unittest evolution.test_ipc` and `python -m evolution.run evidence/ipc-stale-unblock.json` | The graph blocks a release that admits a stale unblock against a reused receive identifier. A guard enables the positive control. A separate interpreter checks the replay. Channel and handler behavior are modeling declarations. |
| Portable C extraction | `python -m unittest evolution.test_qnx` | Literal octet payload declarations and pinned, reviewed copy sites constrain the graph. Arbitrary C++, opaque macros, offsets, packing and target alignment remain unsupported. |
| Required source verification | `python -m evolution.sourcecheck MODEL CHECKOUT --proof PROOF` or `concord MODEL --require-source CHECKOUT` | Re-extraction checks source-derived link constraints. Modified constraints are rejected. The repository origin and manual lifecycle declarations remain trust inputs. |
| Real revision pairs | Commands in [QNX integration](QNX_INTEGRATION.md) | QPP playback source bounds give a connector-first strategy and block the producer-first move. The BSP payload pair and QPP volume pair supply narrower identity controls. |
| Operation effects | `python -m unittest evolution.test_ipc` | Identical-value replacement permits repeat application under an explicit declaration. Counted increment and actuation retain their exactly-once obligation. Ownership and multi-operation sequence predicates are unsupported. |
| Proof scaling | `python -m unittest evolution.test_graphcodec` and `python -m evolution.graph_bench` | The compact loss checker verifies exact reachability and excludes goals within the horizon. Eight and ten components verify under the existing byte limit. The eleven-component loss returns UNKNOWN at the state cap. |
| Scientific regression | `sha256sum -c evidence/graph.freeze`, `sha256sum -c evidence/freeze`, `python -m evolution.bench` | Original frozen cases remain intact. Runtime and proof size measurements refer to the recorded host run. |
| Browser | Run the build and `PYTHONPATH=. python web/graph_browser_test.py` | Shared Python validation with source inspection, lifecycle diagnostics and certificate import. Browser evidence uses imported declarations. Source re-extraction requires the CLI and a checkout. |
| Deployment and competition | `node web/verify-source.test.mjs` | Static Netlify config and guarded repository source. Cloud access to the dashboard returns 403. Competition eligibility and deadline supplied by the owner. |

The graph still settles requests at supported release boundaries. A pending operation can straddle one modeled move. Arbitrary histories spanning several releases, general multiple outstanding requests, repeated interruptions and automatic validation of a production drain are outside the verified scope. Rollback follows explicit edges from the current version assignment and cannot restore prior committed effects.

## QNX 8.0 semantics references

The supplied documentation facts distinguish SEND-blocked, REPLY-blocked, and reply completion, plus notification handling and MsgInfo revalidation. The receive identifier and race trace use bounded model values. Cloud requests to the official docs returned 403. No native target execution was used.

- [Synchronous messaging](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/topic/ipc_Sync_messaging.html)
- [Handling unblock requests](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.resmgr/topic/signals_HANDLING_UNBLOCKING.html)
- [MsgInfo](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/m/msginfo.html)
- [Handling devctl](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.resmgr/topic/messages_HANDLING_devctl.html)

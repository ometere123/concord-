# Competitive source review

Reviewed read-only Git snapshots in temporary directories on 2026-12-15 UTC. The pin table below identifies the exact snapshots. Project test assets and recorded target evidence were inspected where identified. Only runs explicitly listed under host reproduction were executed here. Source paths refer to the named upstream pin. Scope comparisons describe the mechanisms inspected.

| Project | Mechanism inspected and evidence surface | Design lesson and Concord scope |
| --- | --- | --- |
| CONTINUUM | `engine/challenges/planner.py:17` searches beliefs over declared states and observation outcomes. `engine/challenges/checker.py:17` reconstructs observations, checks ranks and binds the acquisition, binary and persistent state identities. `tests/challenges/test_engine.py` attacks incomplete acquisitions and swapped evidence. `evidence/reproduction/qnx-pair-policy/` contains a recorded target reproduction bundle. Strong acquisition binding and multistep recovery. | Bind policy to the complete bounded model and retain independent verification. Concord's specific question is whether independently versioned endpoints can change while wire, semantic and effect constraints hold. CONTINUUM already demonstrates belief-state recovery and certificate verification. |
| Blueprint | `blueprint/contract.py:85` parses architecture contracts and `blueprint/checks.py:77` checks observed trace behavior. Its trace-loss check begins at line 99. The project combines evidence and architecture assertions. | Treat missing evidence as a coverage limit. In Concord, link compatibility constrains each intermediate version state directly. Blueprint's trace evidence can test observations from an actual run. |
| Genesis RT | `host/genesis_rt/build_adapter.py`, `buildset.py` and `causal_run.py` connect generated software to build and experimental evidence. `evidence/qnx8-x86_64-t10-cell-causal-live/verify.py` packages causal verification with captured sources and transcripts. | Preserve artifact identity through the pipeline and archive raw inputs. Concord's declared compatibility model has a narrower runtime claim and focuses on versions of independently maintained software. |
| VssWarden | `src/c/vss_warden_core.c:731` projects catalog leaves, line 873 recovers released signals and line 892 expires leases. `src/c/qpp_warden.c` connects policy to QPP. `tests/qpp-host/integration.c` and `transport.c` cover host integration. | Track actuation ownership and record migration as explicit assumptions. The runtime lease model is richer than Concord's bounded actuation abstraction. Concord asks whether supported metadata and effect contracts allow intermediate releases. |
| SameStop | `host/samestop/verdict.py:182` distinguishes invalid evidence paths. `host/tests/fixtures/case_root/cases/SS-9001-mini/` pairs a recorded synthetic case with expected outputs. | Distinguish a failed replay from a reproduced invariant failure. Concord produces an event witness from a declared version state. SameStop checks repeated replay of captured inputs. |
| qshim | `src/fault.c`, `src/replay.c` and `src/passthru.c` implement interception, faults and replay. `test/client/concur.c` and `test/fixtures/` support behavior checks. | Use explicit interruption boundaries and keep event identifiers stable. Concord explores bounded possibilities from a model. qshim exercises concrete invocations. |
| ResFuzz | `host/resfuzz/dictgen.py`, `testcase.py` and `report.py` build test inputs and triage output. `host/tests/test_sequence.py` and `test_triage_report.py` cover sequencing and reporting. | Preserve reproducible witness inputs and test beyond the individual operation. Concord checks declared interoperability and release choices. |
| QNX Porter | `qnx_porter/advisor.py:53` scans source and line 70 builds advice. `docs/qnx-reports/` includes actual portable reproduction source. | Keep artifact context and actionable unsupported reasons. A successful cross-build could produce layout evidence to supplement Concord's constraints. |
| QNX MCP | `eval/harness/order_check.py` and `eval/tasks/` exercise tool use against task repositories. `.github/workflows/test.yml` and `docs/evidence/` expose verification entry points and logs. | Exercise product workflows through public entry points. Concord keeps the release proof callable from the CLI, SDK and browser. |
| QNX Trace Studio | `tracestudio/analyses.py:341` computes IPC latency and line 378 classifies deadline misses. `tests/kevgen.py` and `tools/drop_buffer.py` make synthetic traces and loss experiments repeatable. | Separate the trace's coverage from the invariant. Concord's finite protocol effects do not cover native timing. |
| resmgr-kit | `src/resmgr_kit/spec.py:47` validates the resource-manager spec, and `render.py:97` generates implementation files. `tests/host/test_render.py` and `test_runner.py` verify generation and invocation. | Validate declarative contracts early, including supported operation kinds. Generated source can offer a bounded extraction input. |
| QNX Live Trace Tap | `livetap/diagnose.py:96` explains dispatch breaches. `tests/test_diagnose_runs.py` and `test_audit_regressions.py` test trace analysis. | Show the precise event or condition behind a failure. Trace timing remains outside the release model. |
| PulseGuard RT | `pulseguard/analysis.py:26` calculates dispatch and wait metrics, exercised by `tests/test_core.py`. | Put results beside their thresholds and assumptions. Preserve the distinction between a run-derived timing signal and model-derived strategy evidence. |
| rtcollector-qnx | `src/core/ring.c`, `collector.c` and `src/outputs/arc_encode.c` connect low-level telemetry and transport. `tests/test_arc_encode.c` and QNX fixtures support transport checks. | Preserve typed records through evidence export. Concord explores persistent operation records within the verifier's model. |
| QX-PROBE | Canonical repository discovered by GitHub search. `qx_probe.py` examines QNX source patterns and `qx_prove.py:146` creates receipts that can be checked at line 162. `tests/test_qx_probe.py`, `test_multifile.py` and `test_prove.py` exercise analysis and receipts. | Preserve locations and keep target evidence distinct from a source check. Concord composes supported extracted facts with release transitions. |

## Host reproduction

- In the pinned CONTINUUM checkout, `python -m unittest tests.challenges.test_engine` passed 13 tests. Tests exercise multistep and conditional policy, saved acquisition evidence, checker independence and missing or malformed observations. This run checks the host implementation using supplied data.
- In the pinned PulseGuard RT checkout, `python -m unittest discover -s tests` passed 9 tests. The CLI fixture reported 32 dispatch pairs, two 250 µs threshold breaches and one observed mutex wait on synthetic input.
- The other repository inspections were source-only. No comparative scoring or native execution was performed.

## Interface references

Tally's `apps/web/app/page.tsx` and `globals.css` use compact hierarchy and a strong single action. Clearing's `apps/web/app/(site)/page.tsx` and `apps/web/app/(app)/ws.css` separate the landing from dense workspaces. The transferable design choices are decisive navigation and a work surface organized around the current object. Jestor could not be cloned from the supplied URL in this environment. No design assets were copied.

## Pinned sources

- [pranav-pokkula/continuum at 8dc7d86659c88b3c90afe64766a6daf51e9900c2](https://github.com/pranav-pokkula/continuum/tree/8dc7d86659c88b3c90afe64766a6daf51e9900c2)
- [DmitriyTopka/qnx-blueprint at 413966ea2869b2b8e7082755bd610d6614801f4a](https://github.com/DmitriyTopka/qnx-blueprint/tree/413966ea2869b2b8e7082755bd610d6614801f4a)
- [toskaman/genesis-rt at 1566960307e32c453c4cb5e091ff9ff5f1a21656](https://github.com/toskaman/genesis-rt/tree/1566960307e32c453c4cb5e091ff9ff5f1a21656)
- [GGGODLIN/qnx-vss-warden at 2d91622f2f6bc1b4a6c569376ee38e9c3e22bda8](https://github.com/GGGODLIN/qnx-vss-warden/tree/2d91622f2f6bc1b4a6c569376ee38e9c3e22bda8)
- [Nataniel0212/samestop at c0017da55e2e942991ef49cd8ef42774875ca8eb](https://github.com/Nataniel0212/samestop/tree/c0017da55e2e942991ef49cd8ef42774875ca8eb)
- [Class-now/qshim at b4ddddfe8c222e3ebdb9fb3867d0cf5941033f2b](https://github.com/Class-now/qshim/tree/b4ddddfe8c222e3ebdb9fb3867d0cf5941033f2b)
- [itulo/resfuzz at 8ddd6d0f2006ecfcec884c7d953c744710142f9d](https://github.com/itulo/resfuzz/tree/8ddd6d0f2006ecfcec884c7d953c744710142f9d)
- [thegoodengineers/qnx-porter at 8e3ba5784faf392b9f3e978c79a5d07512dad7fb](https://github.com/thegoodengineers/qnx-porter/tree/8e3ba5784faf392b9f3e978c79a5d07512dad7fb)
- [NikhilGogu/qnx-mcp at dfea83cc477bc55682e8930f122059786d611c18](https://github.com/NikhilGogu/qnx-mcp/tree/dfea83cc477bc55682e8930f122059786d611c18)
- [NikhilGogu/qnx-trace-studio at b264346baf3b62766f51215a726196035f4233d4](https://github.com/NikhilGogu/qnx-trace-studio/tree/b264346baf3b62766f51215a726196035f4233d4)
- [Tharun2075/resmgr-kit at 07b929935eb431ba6638aaa6eea93fd0ceff0aa8](https://github.com/Tharun2075/resmgr-kit/tree/07b929935eb431ba6638aaa6eea93fd0ceff0aa8)
- [tydavid5/qnx-live-trace-tap at d001bee100cea81b148b91f32952ff39aa5a3ffb](https://github.com/tydavid5/qnx-live-trace-tap/tree/d001bee100cea81b148b91f32952ff39aa5a3ffb)
- [samertall/pulseguard-rt at 3dff21192a2d67824fc7433da059993332cfd0c7](https://github.com/samertall/pulseguard-rt/tree/3dff21192a2d67824fc7433da059993332cfd0c7)
- [Basekick-Labs/rtcollector-qnx at 3cbd1c4a9e2dc7d1703b2e27d1e41ab17869067c](https://github.com/Basekick-Labs/rtcollector-qnx/tree/3cbd1c4a9e2dc7d1703b2e27d1e41ab17869067c)
- [bibidee/tally at 85708c64dd88efa0ecb044a337016b7f781dc251](https://github.com/bibidee/tally/tree/85708c64dd88efa0ecb044a337016b7f781dc251)
- [ometere123/clearing at 1e21150eec6f47b755d44a83df7f286ebe37895e](https://github.com/ometere123/clearing/tree/1e21150eec6f47b755d44a83df7f286ebe37895e)
- [ometere123/jestor unavailable](https://github.com/ometere123/jestor)
- [tgg49099-dotcom/qnx-qx-probe at 34935535ef7fe104f1ba8930c83144ea8b4dac05](https://github.com/tgg49099-dotcom/qnx-qx-probe/tree/34935535ef7fe104f1ba8930c83144ea8b4dac05)

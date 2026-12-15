# QNX source integration

The SDK-independent entry point is `python -m evolution.qnx`. It reads only local Git blobs addressed by full commit and path. It never executes source or repository scripts. A catalog projection records bytes, revision, leaf UUID and source line. This establishes local extraction provenance. The local Git checkout and its origin remain part of the trust boundary. A user can edit exported graph JSON, including evidence fields, and a valid graph proof then applies to the edited graph.

## QPP source to graph

Two upstream revisions contain the same supported front audio volume actuation interface. The releases differ in build files and sample paths. The three QPP C files used by the projection and the catalog leaf are unchanged.

```sh
git clone https://github.com/qnx/qnx-posix-publish-subscribe /tmp/qpp-review
python -m evolution.qnx bind-qpp evolution/qnx-qpp-template.json /tmp/qpp-review \
  front-volume Vehicle/Cabin/AudioZone/Front/Volume >/tmp/qpp-bound.json
diff -u evidence/qnx-qpp-pair.json /tmp/qpp-bound.json
python -m evolution.run /tmp/qpp-bound.json
python -m unittest evolution.test_qnx
```

The template binds publisher offers and server acceptance on the same named QPP control path for each catalog revision. The adapter supplies the octet wire identifier and catalog unit and range. `qpp/value.c:68` uses `sizeof(uint8_t)` for this representation. `qpp/catalog.c:275–285` creates a control file for an actuator leaf. `qpp/iowrite.c:53–79` checks request byte counts and calls the binary writer. The adapter confines its rule to scalar unsigned octets and pins all three implementation file hashes. It does not interpret the target header that carries the write request. The catalog bounds are an engineering contract, and the binding does not assume kernel enforcement of those bounds. Reliable observations, persistent deduplication, transfer and fresh attempt behavior are explicit model assumptions. The publisher is a modeled consumer of catalog projections. No source analysis of its application control flow was performed. The successful proof therefore applies to that declared lifecycle and projected QPP edge.

The real revision pair produced a checked graph PASS. Changing the accepted unit in a test produced an independently checked NO_STRATEGY. That edit is a mutation. The adapter does not establish a new QPP defect.

## Additional pinned artifacts

| Repository | Inspected revision and path | Actual result and boundary |
| --- | --- | --- |
| QNX QPP | `535729a7f509f5bd3dd5b0e31f60a4dd3614f5e8` and `b5ca892f37464bea4ff88db3fdbbb2cc651da6a8`, `qpp/{value,catalog,iowrite}.c` and `signal-framework/signal-service/etc/signal_catalog.json` | Catalog constraints used by the release graph. Explicit lifecycle declarations required. |
| COVESA VSS | v3.0 `525e2bd00ddf061851bdc75e849178e5d3ad5833`, v3.1 `a2503059cedbeb5058e701004a491ffacd406aae`, `spec/Cabin/Infotainment.vspec` | A direct declaration for `Media.Played.PlaybackRate` is absent in the first file and present at line 52 in the second. UNKNOWN for compatibility because the projection does not resolve includes or link to a deployed ABI. |
| QNX Ports build-files | `445c4026dfc3abe0b2314355bb974073829e0484`, `ports/weston/backends/qnx-screen/qnx-screen-event-monitor.c` | `MsgReceive` at line 52 and send-pulse call sites. UNKNOWN for header layout, channel flags and race behavior. |
| QNX Raspberry Pi BSP | `573dda1a1ca387551e5413eeb84db5a4721e5ce3`, `src/hardware/support/bcm2712/fan/resmgr.c`, `src/hardware/devb/sdmmc/public/hw/dcmd_sim_mmcsd.h` | Resource-manager registration and symbolic devctl declarations observed. UNKNOWN for target sizes and numeric command IDs. |
| QNX Workshop | `3caf877fd88d9d2447303f2d0be1b7a6b7be4cdc`, `c/src/traffic-lights.c` | Hardware-dependent example outside the current interaction extractor. |
| QNX Toolkit examples | `6d60103b715ec4dd5beed8987d74a2cf8f0bfb27`, `valgrind-workflow/.vscode/{launch,tasks}.json` | Remote Valgrind workflow configuration. No message contract analyzed. |
| QNX codelabs | `eaddbfbcb271db18645fc760ee411c0293a30d6a`, `docs/apk-based-cross-compile/codelab.json` | Cross-compilation tutorial structure. No interface facts asserted. |

Reproduce the inventory JSON with `python -m evolution.qnx inventory CHECKOUT REVISION PATH`, which exits 2 for UNKNOWN. It surfaces message calls or declarations, handler assignments, struct and command names, unblock and disconnect constants. Source patterns are token observations. Macros, indirect calls, conditional compilation, target struct layout, numeric devctl derivation and handler semantics require separate verified facts. The VSpec command is `python -m evolution.qnx vss-diff CHECKOUT OLD_SHA NEW_SHA spec/Cabin/Infotainment.vspec Media.Played.PlaybackRate` and also exits 2.

QNX official IPC documentation requests to the qnx.com and www.qnx.com hostnames returned HTTP CONNECT 403. Public Git sources above establish the narrower observations. No reference source was copied into this repository, compiled or run.

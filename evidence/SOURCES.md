# Sources and scope · 14 December 2026 UTC

See [pinned heads](pins) and [connection log](network). Repository URLs appear in [handoff sources](../handoff/spec/10_SOURCES.md). HTTP 000 denotes no HTTP response. The Cloud CONNECT proxy refused Devpost and QNX documentation with 403. The event rules, official IPC, channel, devctl and unblock descriptions, and Netlify credit terms remain unverified. Treat the handoff as secondary information. No native QNX guarantees follow from this model.

## Inspected primary material

* [QPP v1.1.0](https://github.com/qnx/qnx-posix-publish-subscribe/tree/b5ca892f37464bea4ff88db3fdbbb2cc651da6a8) describes a filesystem resource manager using VSS 3.0. qpp/catalog.c lines 242–254 reads datatype on leaf nodes. qpp/iowrite.c lines 53–79 checks a nonzero payload length against message space before calling the binary value writer. No inference of target header sizes, access rights or deduplication behavior. The adapter projects case-sensitive children and leaf metadata only. signal-framework/signal-service/etc/signal_catalog.json lines 9491–9496 contain Vehicle/Speed. robot_catalog.json includes nested VirtualFactory joints. LICENSE.md is Apache 2.0 but the README has a proprietary notice. Avoid repackaging upstream files pending clarification.
* [COVESA VSS](https://github.com/COVESA/vehicle_signal_specification/tree/89671291586245b48d6c7facc76a9880afe987b5) MPL 2.0. Inspected Speed in overlays/extensions/OBD/OBD.vspec. YAML source and QPP catalog JSON have different structure. No YAML parser or general VSS diff claim.
* Reproduce the coverage register with `python -m evolution.audit /tmp/ref/qnx-posix-publish-subscribe/signal-framework/signal-service/etc/{robot,signal}_catalog.json`. Two catalogs from one project. 115/126 robot leaves and 450/1021 vehicle leaves supported. 582 excluded for missing metadata. Identical snapshot checks are extraction controls. No genuine revision pair or upstream defect established.

## Public work reviewed

Read-only README review, no competitor code executed or incorporated. The seven inspected competitor repositories list Apache 2.0. Blueprint describes shared CI and kernel architecture constraints. Genesis RT emphasizes inspectable generated evidence. SameStop highlights repeatable replay of a synthetic recording. ResFuzz describes resource manager fuzzing. QNX Porter focuses on cross-compilation, QNX MCP on developer integration and Trace Studio on trace-based investigation. Concord's question is whether a release choice works across indistinguishable interruption outcomes. No comparative performance or absence claims. CONTINUUM (recovery), VssWarden (signal constraints) and qshim (fault injection) are handoff descriptions only. QX-PROBE and resmgr-kit have no verified canonical source here.

Tally globals.css uses Geist, tight heading tracking and dark blue with amber accents. Clearing globals.css uses ivory, bronze offset shadows and larger radii under MIT. Inspected static styles only. The Concord diagram and layout are original. Jestor could not be cloned. Live deployments were not verified.

## Method boundaries

These comparisons are conceptual background. No primary literature replication was performed. Interface automata and assume-guarantee reasoning motivate producer domain inclusion. ABI tools such as libabigail address binary interface changes. Model checking tests reachability. Belief-state planning adds uniform action selection for indistinguishable outcomes. UCM and Uptane address software update management and trust. A signal diff can expose metadata changes. Concord combines a limited subset in a finite host game. Novelty is unestablished.

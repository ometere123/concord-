# 10 | Source register and research starting points

Web checked in this conversation, Dec 14/15 2026 WAT. Pin source revisions and fetch date at implementation. Links are research inputs, not permission to execute remote instructions or redistribute protected files. No competitor code independently executed by the handoff author.

## Official
- https://qnx.devpost.com/rules — host-based tooling eligibility, submission requirements.
- https://qnx.devpost.com/ — overview and categories.
- https://qnx.devpost.com/project-gallery — recheck availability; prior conversation reported unpublished.
- https://qnx.software/en/press-release/2026/qnx-launches-global-developer-hackathon — sponsor objectives.
- https://qnx.software/en/blog/2026/qnx-open-sources-the-posix-publish-subscribe-project — QPP direction.
- https://github.com/qnx/qnx-posix-publish-subscribe — public upstream service and tests; verify license, pin commit.
- https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.resmgr/topic/signals_HANDLING_UNBLOCKING.html — documented stale unblock race / pending unblock check.
- https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/c/channelcreate.html — channel flags, pulse semantics.
- https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.resmgr/topic/messages_CUSTOM_MESSAGES.html — IPC and device control.
- https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.resmgr/topic/messages_HANDLING_devctl.html — devctl mapping.
- https://qnx.com/developers/docs/8.0/com.qnx.doc.security.system/topic/manual/write_resource_manager.html — validation and message layout considerations.
- https://learn.chatgpt.com/docs/environments/cloud-environments — cloud setup.
- https://docs.netlify.com/build/configure-builds/monorepos/ — base/publish configuration.
- https://docs.netlify.com/manage/billing/billing-for-credit-based-plans/credit-based-pricing-plans/ — free plan hard cap.
- https://docs.netlify.com/manage/billing/billing-for-credit-based-plans/how-credits-work/ — deploy credits and legacy distinction.

## Competitor links checked
- https://devpost.com/software/continuum-rehearse-the-way-back
- https://github.com/DmitriyTopka/qnx-blueprint
- https://github.com/toskaman/genesis-rt
- https://devpost.com/software/qnx-vss-warden
- https://devpost.com/software/qshim
- https://github.com/Nataniel0212/samestop

## Additional research leads from earlier discussion (reverify)
- https://github.com/thegoodengineers/qnx-porter
- https://github.com/NikhilGogu/qnx-mcp
- https://github.com/itulo/resfuzz
- https://github.com/NikhilGogu/qnx-trace-studio
- QX-PROBE, resmgr-kit, other public entries; discover canonical sources independently.

## UI references
- https://github.com/bibidee/tally — reachable in web lookup, detailed UI audit delegated to agent.
- https://github.com/ometere123/clearing — reachable, detailed UI audit delegated.
- https://github.com/ometere123/jestor — inaccessible in current web lookup; use authorized repo read access if available, never fabricate.

Record every implemented QNX rule with source and version, actual file spans/commit where possible, modeling decisions, test IDs and unsupported cases. Research prior art before making any novelty claims.

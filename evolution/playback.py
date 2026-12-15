"""Pinned QPP playback socket frame bounds, with explicit lifecycle assumptions."""

import argparse
import hashlib
import json
import re
import subprocess

from .qnx import git_blob

HEADER = "lib/libplayback/public/playback/signal_event.h"
CODEC = "lib/libplayback/signal_event.c"
CODEC_DIGEST = "9ac9e2e7bda94d3eb41d2ac505a8366542185f1e327c3d5e36ad59ad2bc44d2a"
REVISIONS = {
    "535729a7f509f5bd3dd5b0e31f60a4dd3614f5e8": "27fce7a100b5a49f209d49aca5e8146440b6fed6df7d168fb4026acd75b63525",
    "b5ca892f37464bea4ff88db3fdbbb2cc651da6a8": "6d0060ad2b2465085ec65c76117456caae182503a9b05e90bde087038470c83b",
}


def frame(repo, revision):
    header = git_blob(repo, revision, HEADER)
    codec = git_blob(repo, revision, CODEC)
    header_hash = hashlib.sha256(header).hexdigest()
    if (
        header_hash != REVISIONS.get(revision)
        or hashlib.sha256(codec).hexdigest() != CODEC_DIGEST
    ):
        raise ValueError("Unreviewed QPP playback declaration or codec")
    text = header.decode()
    bound = re.search(
        r"#define MAX_MSG_SIZE\s+\((\d+)UL - \(2UL \* sizeof\(uint32_t\)\)\)", text
    )
    key = re.search(r"#define SINGLE_EVENT_ID\s+\((0x[\da-fA-F]+)\)", text)
    if bound is None or key is None:
        raise ValueError("Missing playback frame definitions")
    return {
        "artifact": HEADER,
        "revision": revision,
        "sha256": header_hash,
        "line": text.count("\n", 0, bound.start()) + 1,
        "message": key[1],
        "payloadMax": int(bound[1]) - 8,
    }


def model(repo):
    facts = [frame(repo, rev) for rev in REVISIONS]
    contracts = {
        version: dict(
            wire=f"QPP playback {fact['message']} host-order u32 pair plus NUL-terminated data",
            unit="octets",
            min=1,
            max=fact["payloadMax"],
        )
        for version, fact in zip(("old", "new"), facts)
    }
    components = ("Playback tool", "Playback connector")
    return {
        "schema": "concord/graph-1",
        "components": {name: ["old", "new"] for name in components},
        "initial": dict.fromkeys(components, "old"),
        "goal": dict.fromkeys(components, "new"),
        "moves": {name: [["old", "new"]] for name in components},
        "horizon": 2,
        "links": [
            {
                "id": "QPP playback record",
                "client": components[0],
                "server": components[1],
                "operation": "write",
                "offers": {v: dict(row, fresh=False) for v, row in contracts.items()},
                "accepts": {
                    v: dict(row, durable=True, key="logical")
                    for v, row in contracts.items()
                },
                "observe": True,
                "transfer": False,
                "pending": False,
                "provenance": {
                    "class": "pinned-source",
                    "artifact": HEADER,
                    "codec": CODEC,
                    "codecSha256": CODEC_DIGEST,
                    "facts": facts,
                    "assumptions": "Equal host byte order, 8-bit bytes, successful frames satisfy NUL termination. Drain before release. Lifecycle fields are declarations, not observations.",
                },
            }
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout")
    try:
        print(json.dumps(model(parser.parse_args().checkout), indent=2))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps(dict(status="UNKNOWN", reason=str(exc))))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

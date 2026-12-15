"""SDK-free QNX source inventory and QPP narrow contract extraction.

This module never preprocesses, compiles, or executes inspected source.
"""

import argparse
import hashlib
import json
import re
import subprocess

from .catalog import unique
from .run import read

QPP_REPOSITORY = "https://github.com/qnx/qnx-posix-publish-subscribe"
CATALOG = "signal-framework/signal-service/etc/signal_catalog.json"
MAX_BYTES = 4_000_000
REVISION = re.compile(r"[a-f0-9]{40}")
PATH = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*")
C_TOKENS = re.compile(
    r'/\*[\s\S]*?(?:\*/|$)|//[^\n]*|"(?:\\[\s\S]|[^"\\])*"'
    r"|'(?:\\[\s\S]|[^'\\])*'|[a-zA-Z_][a-zA-Z_0-9]*|[^\s]"
)
CALLS = {
    "MsgSend",
    "MsgReceive",
    "MsgReply",
    "MsgError",
    "MsgInfo",
    "ChannelCreate",
    "ConnectAttach",
    "ConnectDetach",
    "devctl",
    "devctlv",
    "resmgr_attach",
    "iofunc_func_init",
    "MsgReceivePulse",
    "MsgSendPulse",
}
PULSES = {
    "_PULSE_CODE_UNBLOCK",
    "_PULSE_CODE_DISCONNECT",
    "_NTO_CHF_UNBLOCK",
    "_NTO_CHF_DISCONNECT",
}
ABI = {
    "__DIOF",
    "__DIOT",
    "__DIOTF",
    "__DION",
    "struct",
    "union",
    "static_assert",
    "_Static_assert",
}
QPP_VALUE_REVISION = "b5ca892f37464bea4ff88db3fdbbb2cc651da6a8"
QPP_SOURCE_HASHES = {
    "qpp/value.c": "8b2b63c0476c9cfe402636e2e78e0fc9d35c5019cd4a8f41995df07ed6674237",
    "qpp/catalog.c": "e1b9ce8417c3a88ac1e1e2b93ad09862edd1c868f460b2b70f33e20758aca227",
    "qpp/iowrite.c": "eb576385e50fc8a25539f8c8e8950ba00dee225832f12b41b55472870a6596ff",
}


def at(raw, path, revision):
    return dict(file=path, revision=revision, sha256=hashlib.sha256(raw).hexdigest())


def inventory(raw, path, revision=None):
    """Report source tokens, with an explicitly unresolved runtime contract."""
    if len(raw) > MAX_BYTES:
        raise ValueError("Source exceeds size limit")
    text = raw.decode()
    tokens = [
        t
        for t in C_TOKENS.finditer(text)
        if not t.group().startswith(("/*", "//", '"', "'"))
    ]
    facts = []
    for index, token in enumerate(tokens):
        name = token.group()
        next_token = tokens[index + 1].group() if index + 1 < len(tokens) else ""
        if name in CALLS and next_token == "(":
            kind = "call-or-declaration"
        elif name in PULSES:
            kind = "pulse-token"
        elif name in ABI or name.startswith(("DCMD_", "_IO_")):
            kind = "representation-token"
        elif (
            name in {"devctl", "read", "write", "unblock", "close_ocb"}
            and next_token == "="
        ):
            kind = "handler-assignment-token"
        else:
            continue
        facts.append(
            dict(symbol=name, kind=kind, line=1 + text.count("\n", 0, token.start()))
        )
        if len(facts) >= 256:
            break
    return dict(
        status="UNKNOWN",
        evidence="lexical inventory",
        artifact=at(raw, path, revision),
        facts=facts,
        truncated=len(facts) == 256,
        reason="Macros, target ABI, reachability and request effects require independent facts",
    )


def git_blob(repo, revision, path):
    if (
        not REVISION.fullmatch(revision)
        or not PATH.fullmatch(path)
        or ".." in path.split("/")
    ):
        raise ValueError("Expected a full commit SHA and relative artifact path")

    def invoke(*args):
        return subprocess.run(
            ["git", "-C", str(repo), *args], check=True, timeout=10, capture_output=True
        ).stdout

    if invoke("cat-file", "-t", revision).strip() != b"commit":
        raise ValueError("Revision must identify a Git commit")
    obj = f"{revision}:{path}"
    if invoke("cat-file", "-t", obj).strip() != b"blob":
        raise ValueError("Expected a tracked file")
    if int(invoke("cat-file", "-s", obj)) > MAX_BYTES:
        raise ValueError("Artifact exceeds size limit")
    return invoke("cat-file", "blob", obj)


def vss_leaf(raw, signal, revision):
    """Project the octet-backed QPP actuator contract from catalog bytes."""
    text = raw.decode()
    content = text.lstrip()
    if content.startswith("/*"):
        content = content.split("*/", 1)[1]
    node = json.loads(content, object_pairs_hook=unique)
    for part in signal.split("/"):
        node = node[part]
        node = node["children"] if "children" in node else node
    if node.get("datatype") != "uint8" or node.get("type") != "actuator":
        raise ValueError("Only scalar uint8 actuator contracts are supported")
    unit, low, high = (node.get(k) for k in ("unit", "min", "max"))
    if (
        not isinstance(unit, str)
        or not unit
        or type(low) != int
        or type(high) != int
        or not 0 <= low <= high <= 255
    ):
        raise ValueError("Catalog must specify unit and inclusive integer bounds")
    uuid = node.get("uuid")
    spans = list(re.finditer(r'"uuid"\s*:\s*' + re.escape(json.dumps(uuid)), text))
    if not isinstance(uuid, str) or len(spans) != 1:
        raise ValueError("Cannot uniquely locate leaf provenance")
    line = 1 + text.count("\n", 0, spans[0].start())
    return dict(
        wire=f"qpp-control-u8:{signal}",
        unit=unit,
        min=low,
        max=high,
        evidence=dict(
            at(raw, CATALOG, revision),
            locator="uuid",
            line=line,
            url=f"{QPP_REPOSITORY}/blob/{revision}/{CATALOG}#L{line}",
            kind="extracted",
            uuid=uuid,
            path=signal,
        ),
    )


def bind_qpp(model, repo, link_id, signal):
    """Bind every revision of one QPP graph edge to tracked catalogs.

    All request identifier, persistence and observation fields remain modeled.
    """
    (link,) = [link for link in model["links"] if link["id"] == link_id]
    if link["operation"] != "actuate":
        raise ValueError("Binding requires a QPP actuation edge")
    facts = {}
    for table in ("offers", "accepts"):
        extracted = {}
        for revision, row in link[table].items():
            fact = vss_leaf(git_blob(repo, revision, CATALOG), signal, revision)
            # Require unchanged QPP implementation files used to justify the octet rule.
            for source, expected in QPP_SOURCE_HASHES.items():
                actual = hashlib.sha256(git_blob(repo, revision, source)).hexdigest()
                if actual != expected:
                    raise ValueError(
                        f"Unsupported QPP implementation revision for {source}"
                    )
            extracted[revision] = fact.pop("evidence")
            row.update(fact)
        facts[table] = extracted
    link["provenance"] = dict(
        catalogs=facts,
        request_lifecycle="declared",
        implementation=dict(
            hashes=QPP_SOURCE_HASHES,
            revision=QPP_VALUE_REVISION,
            sources=["qpp/value.c:68", "qpp/catalog.c:275", "qpp/iowrite.c:53"],
        ),
    )
    return model


def vspec_entry(raw, name, path, revision):
    """Extract direct scalar declarations from a single VSpec file."""
    lines = raw.decode().splitlines()
    headers = [i for i, line in enumerate(lines) if line == f"{name}:"]
    if not headers:
        return dict(present=False, source=at(raw, path, revision))
    if len(headers) != 1:
        raise ValueError("Repeated declaration")
    start = headers[0]
    fields = {}
    for line in lines[start + 1 :]:
        if line and not line[0].isspace() and not line.startswith("#"):
            break
        if re.fullmatch(r"  (datatype|type|unit|min|max):.*", line):
            key, value = line.strip().split(":", 1)
            value = value.strip()
            if key in fields or not re.fullmatch(r"[A-Za-z0-9_.%/+-]{1,64}", value):
                raise ValueError(f"Cannot project scalar {key}")
            fields[key] = value
    return dict(
        present=True,
        fields=fields,
        source=dict(at(raw, path, revision), line=start + 1),
    )


def vss_diff(repo, before, after, path, name):
    old = vspec_entry(git_blob(repo, before, path), name, path, before)
    new = vspec_entry(git_blob(repo, after, path), name, path, after)
    return dict(
        status="UNKNOWN",
        reason="Direct declaration diff has no resolved includes, target layout or lifecycle facts",
        old=old,
        new=new,
        changed=old.get("fields") != new.get("fields"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("inventory")
    scan.add_argument("repo")
    scan.add_argument("revision")
    scan.add_argument("path")
    qpp = sub.add_parser("bind-qpp")
    for name in ["model", "repo", "link", "signal"]:
        qpp.add_argument(name)
    diff = sub.add_parser("vss-diff")
    for name in ("repo", "before", "after", "path", "entry"):
        diff.add_argument(name)
    args = parser.parse_args()
    try:
        if args.command == "inventory":
            result = inventory(
                git_blob(args.repo, args.revision, args.path), args.path, args.revision
            )
        elif args.command == "vss-diff":
            result = vss_diff(args.repo, args.before, args.after, args.path, args.entry)
        else:
            model = json.loads(read(args.model), object_pairs_hook=unique)
            result = bind_qpp(model, args.repo, args.link, args.signal)
        print(json.dumps(result, indent=2))
        return 2 if result.get("status") == "UNKNOWN" else 0
    except (
        ValueError,
        OSError,
        subprocess.SubprocessError,
        KeyError,
        TypeError,
        AttributeError,
        RecursionError,
    ) as error:
        print(json.dumps(dict(status="UNKNOWN", reason=str(error))))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

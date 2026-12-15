"""Extract bounded octet payload layouts from tracked C artifacts.

The supported facts are literal uint8_t arrays and constant-length memcpy
sites. Packet framing, aliases, and runtime contracts remain declarations.
"""

import argparse
import json
import re
import subprocess
from copy import deepcopy

from .graph import validate
from .qnx import C_TOKENS, at, git_blob
from .run import parse_json, read

SCHEMA = "qnx-octet-layout/1"
MBOX_FILE = "src/hardware/startup/boards/bcm/bcm2712/mbox.c"
MBOX_HASHES = {
    "fccfad4187405cb0694374f4204ac1d296e51f64": "6df506fc00e908d072514bd2825c206024b2dede3615fe93036393e65cf7c7a4",
    "a48f8b23a850ec04f36804d5cbe6fa95b7ca7d9f": "a18f6e931d45063e20288e1b6e304913508e2872b1cc6c33fbe73fbd1d1bb5e7",
}
IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")


def projection(raw, path, revision, mode, symbol):
    if not IDENTIFIER.fullmatch(symbol) or mode not in ("field", "copy"):
        raise ValueError("Expected a C identifier and field or copy mode")
    artifact = at(raw, path, revision)
    pinned = (
        path == MBOX_FILE
        and symbol == "address"
        and MBOX_HASHES.get(revision) == artifact["sha256"]
    )
    if mode == "copy" and not pinned:
        raise ValueError("A copy site must be in an inspected pinned artifact")
    text = raw.decode()
    if not pinned and re.search(
        r'\\(?:\r?\n)|\?\?/|%:|^\s*#|\b(?:u8|u|U|L)?R"', text, re.MULTILINE
    ):
        raise ValueError("Preprocessing-dependent source is unsupported")
    code = "".join(
        (
            re.sub("[^\n]", " ", tok.group())
            if tok.group().startswith(("/*", "//", '"', "'"))
            else tok.group()
        )
        for tok in token_spans(text)
    )
    if mode == "field":
        pattern = rf"\buint8_t\s+{symbol}\s*\[\s*([1-9][0-9]{{0,5}})\s*\]\s*;"
    else:
        # Match a direct copy of the designated field. The receiving pointer
        # capacity and control flow must be established outside this adapter.
        pattern = (
            r"\bmemcpy\(\s*[A-Za-z_][A-Za-z_0-9]*\s*,\s*"
            r"(?:\(\s*(?:const\s+)?uint8_t\s*\*\s*\)\s*)?"
            rf"(?:[A-Za-z_][A-Za-z_0-9]*\s*(?:\.|->)\s*)+{symbol}"
            r"\s*,\s*([1-9][0-9]{0,5})\s*\)\s*;"
        )
    matches = list(re.finditer(pattern, code))
    if len(matches) != 1:
        raise ValueError("Expected exactly one supported array declaration or copy")
    hit = matches[0]
    if "#" in code[hit.start() : hit.end()]:
        raise ValueError("Preprocessor-expanded declarations are unsupported")
    return dict(
        artifact,
        mode=mode,
        symbol=symbol,
        line=1 + code.count("\n", 0, hit.start()),
        octets=int(hit.group(1)),
    )


def token_spans(text):
    """Return regex spans for tokens and unchanged inter-token whitespace."""
    return re.finditer(C_TOKENS.pattern + r"|\s+", text)


def bind_layout(model, repo, link_id, sources):
    work = deepcopy(model)
    (link,) = [row for row in work["links"] if row["id"] == link_id]
    if set(sources) != {"offers", "accepts"}:
        raise ValueError("Expected offer and accept source maps")
    findings = {}
    for side in ("offers", "accepts"):
        if set(link[side]) != set(sources[side]):
            raise ValueError("Every version requires a source selector")
        findings[side] = {}
        for version, selector in sources[side].items():
            if set(selector) != {"file", "revision", "mode", "symbol"}:
                raise ValueError("Unknown source selector fields")
            raw = git_blob(repo, selector["revision"], selector["file"])
            selected = projection(
                raw,
                selector["file"],
                selector["revision"],
                selector["mode"],
                selector["symbol"],
            )
            findings[side][version] = selected
            nbytes = selected["octets"]
            link[side][version].update(
                wire=f"u8-sequence/{nbytes}", unit="octets", min=nbytes, max=nbytes
            )
    link.setdefault("provenance", {})["layout"] = dict(schema=SCHEMA, sources=findings)
    validate(work)
    return work


def reverify(model, repo, link_id):
    """Check imported source provenance and the actual graph constraints."""
    (link,) = [row for row in model["links"] if row["id"] == link_id]
    claim = link["provenance"]["layout"]
    selectors = {
        side: {
            version: {k: row[k] for k in ("revision", "file", "mode", "symbol")}
            for version, row in claim["sources"][side].items()
        }
        for side in ("offers", "accepts")
    }
    return bind_layout(model, repo, link_id, selectors) == model


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    for command in ("bind", "reverify"):
        q = sub.add_parser(command)
        q.add_argument("model")
        q.add_argument("repo")
        q.add_argument("link")
        if command == "bind":
            q.add_argument("declarations")
    args = p.parse_args()
    try:
        model = parse_json(read(args.model))
        if args.command == "bind":
            result = bind_layout(
                model, args.repo, args.link, parse_json(read(args.declarations))
            )
        else:
            verified = reverify(model, args.repo, args.link)
            result = dict(
                status="PASS" if verified else "FAIL", source_reverified=verified
            )
    except (
        ValueError,
        OSError,
        subprocess.SubprocessError,
        KeyError,
        TypeError,
        AttributeError,
        RecursionError,
    ) as error:
        result = dict(status="UNKNOWN", reason=str(error))
    print(json.dumps(result, indent=2))
    return {"UNKNOWN": 2, "FAIL": 1}.get(result.get("status"), 0)


if __name__ == "__main__":
    raise SystemExit(main())

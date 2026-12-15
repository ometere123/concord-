"""Reproduce every imported source projection against a local Git checkout."""

import argparse
import json
import subprocess
from copy import deepcopy

from .graph import validate
from .qnx import bind_qpp
from .qnxlayout import reverify
from .run import check, parse_json, read


def source_check(model, checkout):
    """Check all graph links or report why a source projection cannot be checked."""
    validate(model)
    if not model["links"]:
        raise ValueError("The model has no source-bound links")
    results = []
    for link in model["links"]:
        provenance = link.get("provenance", {})
        if "layout" in provenance:
            adapter = "octet-layout"
            valid = reverify(model, checkout, link["id"])
        elif "catalogs" in provenance:
            adapter = "qpp-catalog"
            signal = next(iter(provenance["catalogs"]["offers"].values()))["path"]
            valid = bind_qpp(deepcopy(model), checkout, link["id"], signal) == model
        elif provenance.get("class") == "pinned-source":
            from .playback import model as playback_model

            adapter = "qpp-playback"
            valid = playback_model(checkout) == model
        else:
            raise ValueError(f"No supported source projection for {link['id']}")
        results.append(dict(link=link["id"], adapter=adapter, verified=valid))
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model")
    p.add_argument("checkout")
    p.add_argument("--proof", help="Optional strategy or loss certificate")
    args = p.parse_args()
    try:
        model = parse_json(read(args.model))
        links = source_check(model, args.checkout)
        verified = all(link["verified"] for link in links)
        cert = None
        if args.proof:
            cert = check(model, parse_json(read(args.proof)))
        result = dict(
            status="PASS" if verified and cert is not False else "FAIL",
            source_reverified=verified,
            certified=cert,
            links=links,
        )
    except (
        ValueError,
        OSError,
        subprocess.SubprocessError,
        KeyError,
        TypeError,
        AttributeError,
        RecursionError,
        StopIteration,
    ) as error:
        result = dict(status="UNKNOWN", reason=str(error))
    print(json.dumps(result, indent=2))
    return {"PASS": 0, "FAIL": 1, "UNKNOWN": 2}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())

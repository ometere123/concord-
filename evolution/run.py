import argparse, json
import subprocess
from .catalog import unique, bind
from .core import solve as legacy_solve, validate as legacy_validate, digest
from .check import check as legacy_check, replay as legacy_replay


def graph_model(model):
    return isinstance(model, dict) and model.get("schema") == "concord/graph-1"


def check(model, proof):
    if graph_model(model):
        from .graphcheck import check as verify

        return verify(model, proof)
    return legacy_check(model, proof)


def replay(model, witness):
    if graph_model(model):
        from .graphcheck import replay as interpret

        return interpret(model, witness)
    return legacy_replay(model, witness)


def parse_json(raw, limit=65536):
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")
    if len(raw.encode("utf-8")) > limit:
        raise ValueError("File exceeds JSON size limit")

    def reject(value):
        raise ValueError("Nonfinite JSON number: " + value)

    value = json.loads(raw, object_pairs_hook=unique, parse_constant=reject)
    pending = [value]
    while pending:
        element = pending.pop()
        if isinstance(element, str):
            element.encode("utf-8")
        elif isinstance(element, float):
            from math import isfinite

            if not isfinite(element):
                raise ValueError("Nonfinite JSON number")
        elif isinstance(element, list):
            pending.extend(element)
        elif isinstance(element, dict):
            pending.extend(element)
            pending.extend(element.values())
    return value


def analyze(m, proof=None):
    if graph_model(m):
        from .graph import solve

        report = solve(m)
    else:
        report = legacy_solve(m)
    if report["status"] == "UNKNOWN":
        return report
    cert = report.get("certificate") or report.get("loss")
    report["checked"] = check(m, cert) if cert is not None else None
    report["replayed"] = (
        replay(m, report.get("witness")) if report.get("witness") else None
    )
    if not report["checked"] or report["replayed"] is False:
        return dict(
            status="UNKNOWN", reason="Generated evidence failed independent validation"
        )
    if proof is not None:
        report["uploaded"] = check(m, proof)
    return report


def read(file, size=65536):
    with open(file, "rb") as stream:
        data = stream.read(size + 1)
    if len(data) > size:
        raise ValueError("File exceeds limit")
    return data


def main():
    p = argparse.ArgumentParser(description="Bounded QNX host release analysis")
    p.add_argument("model")
    verify = p.add_mutually_exclusive_group()
    verify.add_argument("--check", metavar="PROOF")
    verify.add_argument("--replay", metavar="REPORT")
    p.add_argument("--catalog", nargs=3, metavar=("OLD", "NEW", "PATH"))
    p.add_argument(
        "--require-source",
        metavar="CHECKOUT",
        help="re-extract and verify supported source facts for every graph link",
    )
    args = p.parse_args()
    try:
        m = parse_json(read(args.model))
        if args.catalog:
            a, b, path = args.catalog
            m = bind(m, read(a, 4000000), read(b, 4000000), path)
        if args.require_source:
            from .sourcecheck import source_check

            source_links = source_check(m, args.require_source)
            if not all(link["verified"] for link in source_links):
                raise ValueError(
                    "Re-extracted source constraints disagree with the model"
                )
        if not graph_model(m):
            legacy_validate(m)
        if args.check:
            valid = check(m, parse_json(read(args.check)))
            result = dict(status="PASS" if valid else "FAIL", checked=valid)
        elif args.replay:
            prior = parse_json(read(args.replay, 1048576), limit=1048576)
            valid = (
                isinstance(prior, dict)
                and prior.get("digest") == digest(m)
                and replay(m, prior.get("witness"))
            )
            result = dict(status="PASS" if valid else "FAIL", replayed=valid)
        else:
            result = analyze(m)
            if args.catalog:
                result["model"] = m
        if args.require_source:
            result["sourceVerification"] = source_links
    except (
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        StopIteration,
        OSError,
        RecursionError,
        subprocess.SubprocessError,
    ) as error:
        result = dict(status="UNKNOWN", reason=str(error))
    print(json.dumps(result, indent=2))
    return {"PASS": 0, "UNKNOWN": 2}.get(result["status"], 1)


if __name__ == "__main__":
    raise SystemExit(main())

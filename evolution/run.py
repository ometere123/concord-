import argparse, json
from .catalog import unique, bind
from .core import solve, validate, digest
from .check import check, replay


def analyze(m, proof=None):
    report = solve(m)
    if report["status"] == "UNKNOWN":
        return report
    cert = report["certificate"] or report["loss"]
    report["checked"] = check(m, cert) if cert is not None else None
    report["replayed"] = replay(m, report["witness"]) if report["witness"] else None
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
    args = p.parse_args()
    try:
        m = json.loads(read(args.model), object_pairs_hook=unique)
        if args.catalog:
            a, b, path = args.catalog
            m = bind(m, read(a, 4000000), read(b, 4000000), path)
        validate(m)
        if args.check:
            valid = check(m, json.loads(read(args.check), object_pairs_hook=unique))
            result = dict(status="PASS" if valid else "FAIL", checked=valid)
        elif args.replay:
            prior = json.loads(read(args.replay), object_pairs_hook=unique)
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
    except (ValueError, TypeError, KeyError, OSError, RecursionError) as error:
        result = dict(status="UNKNOWN", reason=str(error))
    print(json.dumps(result, indent=2))
    return {"PASS": 0, "UNKNOWN": 2}.get(result["status"], 1)


if __name__ == "__main__":
    raise SystemExit(main())

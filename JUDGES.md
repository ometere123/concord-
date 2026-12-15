# Concord 0.4 for QNX 8.0

Run the CLI quickstart with Python 3.10 or later. An installable wheel is available in the release package.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install --no-index concord_evolution-0.4.0-py3-none-any.whl
concord evidence/qnx-playback-pair.json
```

Run from the extracted source directory and point the install command to the wheel. This example produces PASS and a checked connector-first policy. Its replay identifies the frame-size contract failure on a producer-first move.

## Full reproduction

Use Python 3.12 on Linux, Node 24.22.3 and Chromium or Google Chrome on PATH.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install . playwright==1.62.0
concord evolution/sample.json > /tmp/result.json
python -c 'import json;print(json.dumps(json.load(open("/tmp/result.json"))["certificate"]))' > /tmp/policy.json
concord evolution/sample.json --check /tmp/policy.json
concord evolution/sample.json --replay /tmp/result.json
sha256sum -c evidence/freeze
python -m unittest discover -s handoff/reference
python -m unittest evolution.test_game
python -m evolution.bench
(cd web && npm ci --ignore-scripts && npm run build)
python -m evolution.preview &
preview=$!
python -m evolution.browser_test
kill "$preview"
```

The sample has a policy PASS, client first. The diagnostic server-first trace ends with two effects. The independent checker prints PASS. Run `concord evolution/pending.json` for NO_STRATEGY (exit 1). Set observe to true in that file to allow a reliable observation of the commit. Unsupported fields such as wire "target" give UNKNOWN (exit 2). The SDK entry point is `evolution.run.analyze(model)`. Use `evolution.check.check(model, policy)` and `evolution.check.replay(model, witness)` for independent validation.

## QPP control

With lawful access to the unmodified QPP checkout at tag v1.1.0, set the shell path below. Neither downloading nor compiling QPP is needed for normal use.

```sh
file=/tmp/ref/qnx-posix-publish-subscribe/signal-framework/signal-service/etc/signal_catalog.json
concord evolution/sample.json --catalog "$file" "$file" Vehicle/Speed > /tmp/control.json
diff evidence/qpp.json /tmp/control.json
```

Compare the projected sensor metadata and SHA-256. Only the catalog metadata is external. The operation and retry behavior are declared examples. For a negative control, change the second signal unit in the exported model to m/s. Mixed pairs then fail exact unit equality. Such edited declarations have no independently authenticated provenance.

## Codelab

Open /codelab on the running preview. Choose Retry sample, run, inspect Interactions and step through Counterexamples. In Overview disable Client first. Rerun to exhaust the remaining order. Enable Observe commit to split the hidden outcomes. Export the policy from Evidence and remove its committed branch. Reimport through Check proof. Uploaded proof should read FAIL even while the computed policy passes. Pending handover provides a second example. See [semantics](evolution/README.md) and [research](evidence/SOURCES.md).

## Recheck a negative result

In the Pending handover sample, run verification and inspect both orders in Transitions. In Evidence choose Export loss proof and then Check proof. The check passes while the strategy verdict remains NO_STRATEGY. The CLI can also check this proof independently.

```sh
python -c 'import json;print(json.dumps(json.load(open("evidence/pending.json"))["loss"]))' >/tmp/loss.json
concord evolution/pending.json --check /tmp/loss.json
```

## Graph codelab

Open the workbench and import `evidence/graph/drained-key-change.json`. The three-component model returns PASS while the Counterexamples tab shows an actuator-first path with duplicate effects. Inspect the checked policy in Transitions. Export the proof in Evidence, then import it through Check proof. Change one digest character and repeat the import to see rejection.

Import `evidence/graph/incompatible-order.json` for NO_STRATEGY. The new gateway requires a wider accepted range, while the new actuator requires stable retry identity when interrupted. Each individual constraint admits an order. The combination excludes both.

```sh
sha256sum -c evidence/graph.freeze
python -m unittest discover -s evolution -t .
python -m evolution.graph_bench
PYTHONPATH=. python web/graph_browser_test.py
```

The final command uses the running static preview. Source-grounded inputs and their limitations appear in the QNX evidence register.

The graph/QPP workflows and current release audit are documented in [QNX integration](evidence/QNX_INTEGRATION.md) and [acceptance](evidence/ACCEPTANCE.md).

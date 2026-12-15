# Concord for QNX 8.0

**Software changes. Guarantees remain.**

A local host tool for checking bounded component releases under uncertain request outcomes. The same Python engine runs on Linux and in a static browser worker. No SDK, credentials or remote analysis service required.

[Judge guide](JUDGES.md) · [Graph model](evolution/GRAPH.md) · [Evaluation](evidence/GRAPH_EVALUATION.md) · [Releases and demo](https://github.com/ometere123/concord-/releases)

Run the flagship case with Python 3.10 or later from the repository root.

```sh
python -m evolution.run evidence/qnx-playback-pair.json
python -m evolution.run evidence/graph/incompatible-order.json
```

The first report checks a connector-first release for a real QPP playback size change and replays a rejected producer-first move. The second reports a checked bounded loss because the semantic and recovery constraints require opposite release orders.

To run the workbench locally, use Node 24 and Python 3.12.

```sh
(cd web && npm ci --ignore-scripts && npm run build)
python -m evolution.preview
```

Open http://127.0.0.1:4243/codelab. See the [QNX integration](evidence/QNX_INTEGRATION.md) for source artifacts and host model assumptions.

![Graph counterexample in the workbench](media/screens/graph-counterexamples.png)

## Legacy two-component model

Compare both upgrade or rollback orders under Transitions. Export a winning policy or a bounded loss proof and recheck it independently using `concord MODEL --check PROOF`. The model and proof remain on the host.

Development and releases use only [main](https://github.com/ometere123/concord-/tree/main). The deploy build verifies the Netlify-provided source URL, branch and production context before installing dependencies. [Deployment and submission checklist](media/SUBMISSION.md).

## Graph verification

Model a finite graph of versioned components and directed release moves, including rollback. Each interaction combines representation, accepted value domain, permitted version pairs and interrupted recovery. Concord searches for a sequence and checks its evidence independently.

```sh
python -m evolution.run evidence/graph/drained-key-change.json
python -m evolution.run evidence/graph/incompatible-order.json
python -m evolution.graph_bench
```

The first model synthesizes a strategy and replays an unsafe alternative. The second shows why a semantic-compatible order and a lifecycle-compatible order can be disjoint. [Graph model](evolution/GRAPH.md) · [Evaluation](evidence/GRAPH_EVALUATION.md) · [Competitive source review](evidence/COMPETITORS.md)

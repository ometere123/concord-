# Concord for QNX 8.0

**Software changes. Guarantees remain.**

A local host tool for checking bounded component releases under uncertain request outcomes. The same Python engine runs on Linux and in a static browser worker. No SDK, credentials or remote analysis service required.

[Model reference](evolution/README.md) · [Judge quickstart](JUDGES.md) · [Evaluation](evidence/REPORT.md) · [Demo](media/demo-0.1.mp4)

```sh
git clone https://github.com/ometere123/concord-.git
cd concord-
python -m evolution.run evolution/sample.json
python -m unittest evolution.test_game
(cd web && npm ci --ignore-scripts && npm run build)
python -m evolution.preview
```

Visit http://127.0.0.1:4243/codelab. The synthetic example passes with a client-first release, but a server-first blind retry duplicates an effect. QPP signal metadata is extracted separately. No native QNX execution or system safety guarantee.

![Workbench](media/screens/Counterexamples.png)

## Legacy two-component model

Compare both upgrade or rollback orders under Transitions. Export a winning policy or a bounded loss proof and recheck it independently using `concord MODEL --check PROOF`. The model and proof remain on the host.

Development and releases use only [main](https://github.com/ometere123/concord-/tree/main). The deploy build verifies the Netlify-provided source URL, branch and production context before installing dependencies. [Deployment and submission checklist](media/SUBMISSION.md).

## Concord 0.3

Model a finite graph of versioned components and directed release moves, including rollback. Each interaction combines representation, accepted value domain, permitted version pairs and interrupted recovery. Concord searches for a sequence and checks its evidence independently.

```sh
python -m evolution.run evidence/graph/drained-key-change.json
python -m evolution.run evidence/graph/incompatible-order.json
python -m evolution.graph_bench
```

The first model synthesizes a strategy and replays an unsafe alternative. The second shows why a semantic-compatible order and a lifecycle-compatible order can be disjoint. [Graph model](evolution/GRAPH.md) · [Evaluation](evidence/GRAPH_EVALUATION.md) · [Competitive source review](evidence/COMPETITORS.md)

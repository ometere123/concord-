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

## Concord 0.2

Compare both upgrade or rollback orders under Transitions. Export a winning policy or a bounded loss proof and recheck it independently using `concord MODEL --check PROOF`. The model and proof remain on the host.

Development and releases use only [main](https://github.com/ometere123/concord-/tree/main). The deploy build verifies the Netlify-provided source URL, branch and production context before installing dependencies. [Deployment and submission checklist](media/SUBMISSION.md).

# Kubernetes Educational Toolkit

Orhan Engineering Labs (OEL) · v0.1.0 pre-release

**Premium Knowledge. Accessible Prices.**

Original educational software companion to *Kubernetes Systems Engineering* by
İzzettin Orhan. It teaches system behavior using small executable models,
synthetic fixtures, local HTTP experiments, and Kubernetes lab manifests.

## Quick start

Python 3.10 or newer is required. The local toolkit uses only the standard
library. From the repository root:

```sh
cd toolkit
python3 -m unittest -v
cd ..
python3 toolkit/preflight.py
python3 toolkit/capstone.py
python3 toolkit/candidate_experiment.py
```

For offline installation, extract the release ZIP to a local directory. No pip packages are required.
For Git users, clone the public repository once it is available, then run the commands above.

On Windows, use `python` instead of `python3` when appropriate.

See [toolkit notes](toolkit/README.md), [integration prerequisites](labs/integration/readiness_dossier.md),
and the [capstone procedure](labs/capstone/README.md).

## Scope and limitations

Local Python tests exercise models, fixture processing, loopback HTTP,
SQLite backup and restore, and a bounded application candidate. They do not certify a production environment. Prior isolated API and Helm verification covered 59 passing checks; live Gateway dataplane and full worker-cluster execution remain OPEN. See [release notes](RELEASE_NOTES.md). Cluster labs require compatible
verified tools and an authorized disposable cluster. Do not apply them to a
production cluster or submit real secrets or customer data. These examples are
educational, not production-ready software.

## License

MIT. See [LICENSE](LICENSE). This license covers the original companion
software, example manifests, tests, fixtures and accompanying software
documentation, not the textbook, cover, or any third-party components.

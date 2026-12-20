# OEL Kubernetes Educational Toolkit — prototype v0.01
Original companion to BOOK54, İzzettin Orhan. Requires Python 3.10+; no third-party dependencies. From this directory run:
```sh
python3 -m unittest -v
```
The model separates replica count, readiness count and request success. It neither connects to nor validates Kubernetes; live cluster tests are separate and pending. The companion software is licensed under MIT; see the repository LICENSE.

## v0.02 extensions
From the toolkit directory: `python3 -m unittest -v`.
From the recovery package root: `python3 toolkit/preflight.py`.
The preflight checks executable discovery, not versions or cluster health.
ownership_fixture.json is synthetic; ownership.py indexes direct owner UID references only.
Live cluster validation remains a separate requirement.

## v0.03 workload laboratories
The source app dockline.py is intentionally not production-grade. Tests cover
route logic, a real local HTTP request, and nominal rollout-budget calculations.
The Dockerfile requires a verified PYTHON_BASE reference. Image builds and all
Kubernetes manifest operations need an authorized isolated kind cluster and are
not certified by the local tests. Follow Chapters 5–9; do not apply the whole
workloads directory indiscriminately. CronJob starts suspended.

## v0.04 connectivity and recovery
From package root run `python3 toolkit/endpoint_report.py toolkit/endpoint_fixture.json`
for synthetic endpoint condition counts and `python3 toolkit/backup_lab.py`
for an actual local SQLite backup and verified restore. The database experiment
uses synthetic events and temporary files only. Its timing is not service RTO.
The five additional manifests are used in Chapters 10–13 in sequence and require
an authorized disposable cluster; Gateway and PVC prerequisites are explicit.

## v0.05 placement and elasticity
capacity.py contains simplified integer calculations for resource slots, node
fragmentation, an idealized HPA ratio, illustrative disruption allowance and
one topology candidate test. It does not reproduce Kubernetes control loops.
The four elasticity manifests support the proposed live labs in Chapters 15–18.
Cluster checks, metrics integration and eviction rehearsal remain separate.

## v0.06 release and policy labs
The chart and operations manifests in labs/operations support Chapters 19–22.
reconcile_plan.py is a pure decision model, not an installed operator. It
refuses foreign or missing ownership, bounds requested replicas, and separates
updates from ready state. The live Helm release, CRD, RBAC and NetworkPolicy
experiments depend on an authorized isolated cluster and compatible tooling.
No policy enforcement or actual release behavior is certified by offline tests.

## v0.07 reliability labs
Run `python3 toolkit/observe_lab.py` from the package root for actual local
HTTP observations of normal and broken service modes. Latencies are measured
on the local host, not a production benchmark. reliability.py provides exact
rational SLI, error-budget, nearest-rank percentile and quorum arithmetic.
The incident and recovery templates in labs/reliability are evidence worksheets;
they do not certify a cluster, HA deployment, upgrade or etcd restore.

## v0.08 integration and capstone
From the package root, run `python3 toolkit/capstone.py`. It imports synthetic
events into a temporary SQLite database, checks duplicate import behavior,
executes actual loopback HTTP requests and compares a separate restored
database's HTTP response. It is not an installed Kubernetes application.
release_gate.py models scope-aware evidence aggregation; it cannot authenticate
evidence. The four cluster gates remain OPEN after the local demonstration.
The integration worksheets are in labs/integration. Run the full suite from
toolkit using `python3 -m unittest -v`. No production secrets or data are needed.

## v0.10 bounded event-backed candidate
`python3 toolkit/candidate_experiment.py` runs actual local HTTP and CLI binary
transfer against separate temporary SQLite files. The source and restore
Deployments, PVCs, Services, Dockerfile.capstone and procedure in Chapter 30
provide the single-replica cluster candidate. No real Kubernetes execution or
image build is claimed. The candidate's read-only HTTP routes are educational,
not suitable for untrusted networks. The recovery command refuses an existing
destination and requires the snapshot checksum. Do not scale the Deployments.

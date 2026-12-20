# Event-backed single-instance candidate (Chapter 30)
Prerequisites: the disposable kind-book54-lab context/namespace from Chapter 3,
Docker, a verified compatible Python base digest, a default lab StorageClass
supporting the two 1Gi claims, and permissions to create the named objects and exec.
Build from package root with the Dockerfile.capstone. The source and restore roles
have separate names, volumes and internal Services. Do not scale either workload;
Recreate is the nominal update strategy, not a distributed single-writer lock.
No init job writes to the restore target. Observe Running before seeding/restoring;
Ready intentionally remains false until data is present. Do not use a force delete.
Read Chapter 30 for complete commands and stop/check criteria.
No real cluster run, image build, volume permission or routing claim is made.

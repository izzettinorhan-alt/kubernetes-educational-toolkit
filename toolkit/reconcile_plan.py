"""Pure educational reconciliation planner; never calls the Kubernetes API."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Desired:
    uid: str
    replicas: int
    generation: int

    def __post_init__(self):
        if not isinstance(self.uid, str) or not self.uid:
            raise ValueError("owner identity required")
        if type(self.replicas) is not int or not 1 <= self.replicas <= 6:
            raise ValueError("replicas out of teaching bounds")
        if type(self.generation) is not int or self.generation < 1:
            raise ValueError("positive generation required")


@dataclass(frozen=True)
class Observed:
    owner_uid: str
    replicas: int
    ready: int

    def __post_init__(self):
        if not isinstance(self.owner_uid, str):
            raise ValueError("owner identity must be a string")
        if any(type(v) is not int or v < 0 for v in (self.replicas, self.ready)):
            raise ValueError("nonnegative integer counts required")
        # During transitions ready count may exceed desired spec replicas.


def plan(desired, observed):
    if observed is None:
        return {"action": "create", "replicas": desired.replicas}
    if observed.owner_uid != desired.uid:
        return {"action": "conflict"}
    if observed.replicas != desired.replicas:
        return {"action": "update", "replicas": desired.replicas}
    if observed.ready != desired.replicas:
        return {"action": "observe", "ready": observed.ready}
    return {"action": "noop", "observedGeneration": desired.generation}

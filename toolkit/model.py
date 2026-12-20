"""Offline teaching model, not an implementation of Kubernetes controllers."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Observation:
    desired: int
    existing: int
    ready: int
    successful_requests: int
    total_requests: int

    def __post_init__(self):
        values = (self.desired, self.existing, self.ready,
                  self.successful_requests, self.total_requests)
        if any(type(v) is not int or v < 0 for v in values):
            raise ValueError("counts must be nonnegative integers")
        if self.ready > self.existing:
            raise ValueError("ready count cannot exceed existing count")
        if self.successful_requests > self.total_requests:
            raise ValueError("success count cannot exceed total")

    @property
    def replica_gap(self) -> int:
        return self.desired - self.existing

    @property
    def readiness_gap(self) -> int:
        return self.desired - self.ready

    @property
    def request_success_ratio(self) -> float | None:
        if self.total_requests == 0:
            return None
        return self.successful_requests / self.total_requests

"""Integer teaching arithmetic; not Kubernetes scheduler/HPA/PDB logic."""
from dataclasses import dataclass


def nonnegative(*values):
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("nonnegative integer values required")


@dataclass(frozen=True)
class Resources:
    cpu_m: int
    memory_mib: int

    def __post_init__(self):
        nonnegative(self.cpu_m, self.memory_mib)

    def slots(self, request):
        if not request.cpu_m or not request.memory_mib:
            raise ValueError("positive requests required")
        return min(self.cpu_m // request.cpu_m,
                   self.memory_mib // request.memory_mib)


def remaining(allocatable, committed):
    return Resources(max(0, allocatable.cpu_m - committed.cpu_m),
                     max(0, allocatable.memory_mib - committed.memory_mib))


def fixed_node_slots(nodes, request):
    return sum(node.slots(request) for node in nodes)


def basic_hpa(current, observed, target, minimum, maximum):
    """Ideal metric ratio only; no tolerance or missing-data handling."""
    nonnegative(current, observed, target, minimum, maximum)
    if not target or minimum < 1 or maximum < minimum or current < 1:
        raise ValueError("invalid teaching bounds or target")
    raw = (current * observed + target - 1) // target
    return min(maximum, max(minimum, raw))


def allowed_disruptions(healthy, minimum_healthy):
    """Illustrative integer difference; not actual PDB status."""
    nonnegative(healthy, minimum_healthy)
    return max(0, healthy - minimum_healthy)


def simple_spread(counts, max_skew):
    """Return feasible candidate indexes for a single hypothetical constraint."""
    counts = tuple(counts)
    nonnegative(max_skew, *counts)
    if not counts or max_skew == 0:
        raise ValueError("nonempty counts and positive max_skew required")
    # Global minimum is computed from the existing eligible domain counts.
    return [i for i, c in enumerate(counts) if c + 1 - min(counts) <= max_skew]

"""Small educational SLI and quorum arithmetic, not production monitoring."""
from fractions import Fraction
import math


def valid_count(*values):
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("nonnegative integers required")


def sli(good, total):
    valid_count(good, total)
    if good > total:
        raise ValueError("good cannot exceed total")
    return Fraction(good, total) if total else None


def error_budget(good, total, target_bp):
    observed = sli(good, total)
    valid_count(target_bp)
    if not 0 < target_bp < 10000:
        raise ValueError("target must be between 0 and 10000 basis points")
    if observed is None:
        return None
    allowed = Fraction(10000-target_bp, 10000)
    bad = total-good
    return {"allowed_failures": total*allowed,
            "remaining": total*allowed-bad,
            "burn_rate": (1-observed)/allowed,
            "meets_target": observed >= Fraction(target_bp, 10000)}


def nearest_rank(samples, percentile):
    if type(percentile) is not int or not 1 <= percentile <= 100:
        raise ValueError("integer percentile 1..100 required")
    samples = list(samples)
    if any(not math.isfinite(x) or x < 0 for x in samples):
        raise ValueError("finite nonnegative samples required")
    return sorted(samples)[(percentile*len(samples)+99)//100-1] if samples else None


def quorum(members):
    valid_count(members)
    if not members:
        raise ValueError("membership must be positive")
    return members//2+1


def tolerable_failures(members):
    return members-quorum(members)

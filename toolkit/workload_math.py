"""Offline rollout arithmetic, not a scheduler or availability guarantee."""
import re


def budget_value(value, replicas, round_up):
    if type(replicas) is not int or replicas < 0:
        raise ValueError("replicas must be a nonnegative integer")
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]+%", value):
        numerator = int(value[:-1]) * replicas
        return (numerator + 99) // 100 if round_up else numerator // 100
    raise ValueError("budget must be nonnegative integer or percent string")


def rollout_bounds(replicas, max_unavailable, max_surge):
    """Nominal math only; excludes termination and controller fencepost handling."""
    unavailable = budget_value(max_unavailable, replicas, False)
    surge = budget_value(max_surge, replicas, True)
    if unavailable == surge == 0 and replicas > 0:
        raise ValueError("zero effective budget: outside this teaching model")
    return max(0, replicas - unavailable), replicas + surge

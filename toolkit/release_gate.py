"""Educational gate; an evidence index is not proof of authenticity."""
REQUIRED = {
    "artifact": "local",
    "tracking": "local",
    "restore": "local",
    "rollout": "cluster",
    "routing": "cluster",
    "authorization": "cluster",
    "recovery": "cluster",
}


def assess(records):
    if not isinstance(records, dict) or set(records) - set(REQUIRED):
        raise ValueError("unexpected evidence keys")
    outcomes = {}
    for key, scope in REQUIRED.items():
        row = records.get(key)
        if row is None:
            outcomes[key] = "OPEN"
            continue
        if not isinstance(row, dict) or row.get("status") not in ("PASS", "FAIL", "OPEN"):
            raise ValueError("invalid status")
        if row.get("scope") != scope:
            outcomes[key] = "OPEN"
        elif row["status"] == "PASS" and not (
            isinstance(row.get("evidence"), str) and row["evidence"].strip()
        ):
            outcomes[key] = "OPEN"
        else:
            outcomes[key] = row["status"]
    result = ("FAIL" if "FAIL" in outcomes.values() else
              "OPEN" if "OPEN" in outcomes.values() else "PASS")
    return {"result": result, "outcomes": outcomes}


def compare_profiles(left, right):
    """Reject different artifact digests and unsafe teaching-mode promotion."""
    import re
    for profile in (left, right):
        if not isinstance(profile, dict) or not re.fullmatch(
            r"sha256:[0-9a-f]{64}", str(profile.get("digest"))
        ):
            raise ValueError("valid digest required")
        if type(profile.get("replicas")) is not int or profile["replicas"] < 1:
            raise ValueError("positive replica count required")
    return {"same_artifact": left["digest"] == right["digest"],
            "candidate_normal": right.get("mode") == "normal",
            "replica_delta": right["replicas"] - left["replicas"]}

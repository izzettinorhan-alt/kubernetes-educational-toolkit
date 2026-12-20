"""Offline count of endpoint conditions; not a forwarding emulator."""
import json
import sys


def classify(document):
    counts = {"ready": 0, "not_ready": 0, "unknown": 0, "terminating": 0}
    for item in document["items"]:
        for endpoint in item["endpoints"]:
            conditions = endpoint.get("conditions", {})
            if conditions.get("terminating") is True:
                counts["terminating"] += 1
            elif conditions.get("ready") is True:
                counts["ready"] += 1
            elif conditions.get("ready") is False:
                counts["not_ready"] += 1
            else:
                counts["unknown"] += 1
    return counts


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        print(json.dumps(classify(json.load(source)), indent=2))

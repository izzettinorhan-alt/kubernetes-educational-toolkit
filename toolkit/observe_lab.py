"""Bounded local loopback demonstration; never targets a remote host."""
from contextlib import contextmanager
from threading import Thread
from time import monotonic
from urllib.request import urlopen
from urllib.error import HTTPError
from dockline import make_server
from reliability import sli, nearest_rank
import json


@contextmanager
def running(mode):
    with make_server("127.0.0.1", 0, mode) as server:
        worker = Thread(target=server.serve_forever)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            worker.join()


def request(base, path):
    start = monotonic()
    try:
        with urlopen(base + path, timeout=3) as reply:
            code = reply.status
            payload = json.load(reply)
    except HTTPError as error:
        with error:
            code = error.code
            payload = json.load(error)
    return {"path": path, "status": code,
            "good": code == 200 and payload.get("parcel") == "DEMO-001"
                    and payload.get("status") == "in-transit",
            "milliseconds": (monotonic()-start)*1000}


def exercise():
    observations = []
    for mode in ("normal", "broken"):
        with running(mode) as base:
            for _ in range(3):
                observations.append(dict(request(base, "/track"), mode=mode))
            observations.append(dict(request(base, "/live"), mode=mode))
    eligible = [r for r in observations if r["path"] == "/track"]
    good = sum(r["good"] for r in eligible)
    return {"observations": observations, "eligible": len(eligible),
            "good": good, "ratio": str(sli(good, len(eligible))),
            "p95_eligible_ms": nearest_rank([r["milliseconds"] for r in eligible], 95)}


if __name__ == "__main__":
    print(json.dumps(exercise(), indent=2))

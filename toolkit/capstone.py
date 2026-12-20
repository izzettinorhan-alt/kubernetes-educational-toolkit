"""Local, synthetic event import, HTTP read and restoration evidence."""
from contextlib import closing, contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.request import urlopen
from urllib.error import HTTPError
import hashlib
import json
import sqlite3
import tempfile

from backup_lab import copy_database, read_only
from release_gate import assess

EVENTS = [(1, "DEMO-001", "received"), (2, "DEMO-001", "in-transit")]


def import_events(path, events):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS parcel_events("
                   "event_id INTEGER PRIMARY KEY, parcel TEXT NOT NULL, status TEXT NOT NULL)")
        for event_id, parcel, status in events:
            if type(event_id) is not int or event_id <= 0 or not parcel or status not in (
                "received", "in-transit", "delivered"
            ):
                raise ValueError("invalid synthetic event")
            existing = db.execute("SELECT parcel,status FROM parcel_events WHERE event_id=?",
                                  (event_id,)).fetchone()
            if existing is None:
                db.execute("INSERT INTO parcel_events VALUES (?,?,?)",
                           (event_id, parcel, status))
            elif existing != (parcel, status):
                raise ValueError("event identity conflict")


def tracking(path, parcel):
    with closing(read_only(path)) as db:
        row = db.execute("SELECT event_id,status FROM parcel_events "
                         "WHERE parcel=? ORDER BY event_id DESC LIMIT 1",
                         (parcel,)).fetchone()
    return (200, {"parcel":parcel, "event_id":row[0], "status":row[1]}) if row else (
        404, {"error":"unknown parcel"})


@contextmanager
def serve(path):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/track":
                code, payload = tracking(path, "DEMO-001")
            else:
                code, payload = 404, {"error":"unknown path"}
            data = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def get(base, path="/track"):
    try:
        with urlopen(base + path, timeout=3) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        with error:
            return error.code, json.load(error)


def run():
    with tempfile.TemporaryDirectory() as folder:
        source, backup, restored = [Path(folder)/name for name in ("live.db","copy.db","restored.db")]
        import_events(source, EVENTS)
        import_events(source, EVENTS)
        with closing(read_only(source)) as db:
            count = db.execute("SELECT count(*) FROM parcel_events").fetchone()[0]
        with serve(source) as base:
            before = get(base)
            unknown = get(base, "/invalid")
        copy_database(source, backup)
        import_events(source, [(3,"DEMO-001","delivered")])
        with serve(source) as base:
            after = get(base)
        copy_database(backup, restored)
        with serve(restored) as base:
            recovered = get(base)
        if not (count == 2 and before == recovered and before[0] == 200 and
                before[1]["event_id"] == 2 and after[1]["event_id"] == 3 and unknown[0] == 404):
            raise AssertionError("local acceptance not met")
        digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        evidence = {
            "artifact":{"scope":"local","status":"PASS","evidence":"capstone.py SHA-256"},
            "tracking":{"scope":"local","status":"PASS","evidence":"HTTP before and after import"},
            "restore":{"scope":"local","status":"PASS","evidence":"HTTP from restored database"},
        }
        return {"scope":"local loopback, synthetic data", "source_file_sha256":digest,
                "rows_after_duplicate_batch":count, "before":before,"after":after,
                "restored":recovered,"unknown":unknown,
                "backup_sha256":hashlib.sha256(backup.read_bytes()).hexdigest(),
                "gate":assess(evidence)}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))

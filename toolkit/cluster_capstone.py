"""Single-instance synthetic teaching service; not an HA or public API."""
import argparse
from contextlib import closing
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

from backup_lab import copy_database, read_only
from capstone import EVENTS, import_events, tracking

MAX_BYTES = 8 * 1024 * 1024
PARCEL = "DEMO-001"


def observation(path):
    try:
        return tracking(path, PARCEL)
    except sqlite3.Error:
        return 503, {"error": "data unavailable"}


def handler_for(path):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/live":
                code, body = 200, {"alive": True}
            elif self.path in ("/track", "/ready"):
                code, body = observation(path)
                if self.path == "/ready" and code != 200:
                    code = 503
            else:
                code, body = 404, {"error": "unknown path"}
            payload = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
    return Handler


def export_database(path):
    if observation(path)[0] != 200:
        raise ValueError("no usable source data")
    with tempfile.TemporaryDirectory(dir=Path(path).parent) as d:
        snapshot = Path(d) / "snapshot.db"
        copy_database(path, snapshot)
        if snapshot.stat().st_size > MAX_BYTES:
            raise ValueError("snapshot exceeds teaching limit")
        return snapshot.read_bytes()


def restore_database(path, data, expected_sha256):
    path = Path(path)
    if not data or len(data) > MAX_BYTES:
        raise ValueError("invalid snapshot size")
    if hashlib.sha256(data).hexdigest() != expected_sha256:
        raise ValueError("checksum mismatch")
    if path.exists():
        raise FileExistsError("target must be fresh")
    with tempfile.TemporaryDirectory(dir=path.parent) as d:
        source = Path(d) / "snapshot.db"
        candidate = Path(d) / "checked.db"
        source.write_bytes(data)
        copy_database(source, candidate)
        code, body = observation(candidate)
        if code != 200 or body.get("parcel") != PARCEL:
            raise ValueError("missing expected parcel")
        # Exclusive target construction; target is never overwritten.
        copy_database(candidate, path)
    return body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("/data/parcel.db"))
    commands = parser.add_subparsers(dest="action", required=True)
    server = commands.add_parser("serve")
    server.add_argument("--host", default="127.0.0.1")
    server.add_argument("--port", type=int, default=8080)
    commands.add_parser("seed")
    commands.add_parser("advance")
    commands.add_parser("export")
    restore = commands.add_parser("restore")
    restore.add_argument("sha256")
    args = parser.parse_args()
    if args.action == "serve":
        with ThreadingHTTPServer((args.host,args.port),handler_for(args.db)) as http:
            http.serve_forever()
    elif args.action == "seed":
        import_events(args.db, EVENTS)
        print(json.dumps(observation(args.db)[1]))
    elif args.action == "advance":
        if observation(args.db)[0] != 200:
            raise ValueError("seed the source first")
        import_events(args.db, [(3,PARCEL,"delivered")])
        print(json.dumps(observation(args.db)[1]))
    elif args.action == "export":
        sys.stdout.buffer.write(export_database(args.db))
    elif args.action == "restore":
        data = sys.stdin.buffer.read(MAX_BYTES+1)
        print(json.dumps(restore_database(args.db,data,args.sha256)))


if __name__ == "__main__":
    main()

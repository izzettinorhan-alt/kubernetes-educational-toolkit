"""SQLite educational backup and restore with explicit integrity/row checks."""
from contextlib import closing
from pathlib import Path
import sqlite3
import hashlib
import json
import sys
import tempfile
import time


def read_only(path):
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)


def copy_database(source, destination):
    source, destination = Path(source), Path(destination)
    # Exclusive file creation prevents overwriting any existing destination.
    with closing(read_only(source)) as src:
        destination.touch(exist_ok=False)
        try:
            with closing(sqlite3.connect(destination)) as dst:
                src.backup(dst)
                if dst.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                    raise ValueError("integrity check failed")
        except BaseException:
            destination.unlink(missing_ok=True)
            raise


def read_events(path):
    with closing(read_only(path)) as db:
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("integrity check failed")
        return db.execute("SELECT id, status FROM events ORDER BY id").fetchall()


def exercise(directory):
    directory = Path(directory)
    source = directory / "live.db"
    backup = directory / "backup.db"
    restored = directory / "restored.db"
    source.touch(exist_ok=False)
    with closing(sqlite3.connect(source)) as db:
        db.execute("CREATE TABLE events(id INTEGER PRIMARY KEY, status TEXT NOT NULL)")
        db.executemany("INSERT INTO events VALUES (?, ?)",
                       [(1, "received"), (2, "in-transit")])
        db.commit()
    expected = read_events(source)
    copy_database(source, backup)
    with closing(sqlite3.connect(source)) as db:
        db.execute("INSERT INTO events VALUES (3, 'delivered')")
        db.commit()
    start = time.monotonic()
    copy_database(backup, restored)
    actual = read_events(restored)
    if actual != expected or read_events(source) != expected + [(3, "delivered")]:
        raise AssertionError("unexpected recovery state")
    elapsed = time.monotonic() - start
    return {"expected": expected, "restored": actual, "live": read_events(source),
            "backup_sha256": hashlib.sha256(backup.read_bytes()).hexdigest(),
            "restoration_seconds_local": elapsed}


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("Run without arguments; the lab uses a fresh temporary directory")
    with tempfile.TemporaryDirectory() as directory:
        print(json.dumps(exercise(directory), indent=2))

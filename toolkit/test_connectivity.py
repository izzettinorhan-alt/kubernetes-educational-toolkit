import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from endpoint_report import classify
from backup_lab import copy_database, exercise, read_events


class EndpointTests(unittest.TestCase):
    def test_fixture(self):
        document = json.loads(Path(__file__).with_name("endpoint_fixture.json").read_text())
        self.assertEqual(classify(document), {"ready": 1, "not_ready": 1, "unknown": 1, "terminating": 1})

    def test_empty(self):
        self.assertEqual(sum(classify({"items": []}).values()), 0)

    def test_terminating_ready(self):
        self.assertEqual(classify({"items": [{"endpoints": [{"conditions": {"ready": True, "terminating": True}}]}]})["terminating"], 1)


class BackupTests(unittest.TestCase):
    def test_recover_exact_watermark(self):
        with tempfile.TemporaryDirectory() as d:
            r = exercise(d)
            self.assertEqual(r["restored"], [(1, "received"), (2, "in-transit")])
            self.assertEqual(len(r["live"]), 3)
            self.assertEqual(len(r["backup_sha256"]), 64)

    def test_existing_destination_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            r = exercise(d)
            target = Path(d, "restored.db")
            before = target.read_bytes()
            with self.assertRaises(FileExistsError):
                copy_database(Path(d, "backup.db"), target)
            self.assertEqual(target.read_bytes(), before)

    def test_missing_source(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d, "restore.db")
            with self.assertRaises(sqlite3.OperationalError):
                copy_database(Path(d, "missing.db"), target)
            self.assertFalse(target.exists())

    def test_corrupt_source(self):
        with tempfile.TemporaryDirectory() as d:
            source = Path(d, "broken.db")
            source.write_bytes(b"not a database")
            target = Path(d, "restore.db")
            with self.assertRaises(sqlite3.DatabaseError):
                copy_database(source, target)
            self.assertFalse(target.exists())

    def test_missing_schema(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "empty.db")
            with sqlite3.connect(p) as con:
                con.execute("CREATE TABLE unrelated(x)")
            with self.assertRaises(sqlite3.OperationalError):
                read_events(p)

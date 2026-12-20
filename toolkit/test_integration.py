import unittest
import tempfile
from pathlib import Path
from capstone import import_events, tracking, EVENTS, run
from release_gate import assess, compare_profiles, REQUIRED


class GateTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(assess({})["result"],"OPEN")
    def test_complete(self):
        self.assertEqual(assess({key:{"scope":scope,"status":"PASS","evidence":"fixture"}
                                 for key,scope in REQUIRED.items()})["result"],"PASS")
    def test_failure(self):
        self.assertEqual(assess({"routing":{"scope":"cluster","status":"FAIL"}})["result"],"FAIL")
    def test_wrong_scope(self):
        self.assertEqual(assess({"routing":{"scope":"local","status":"PASS","evidence":"fixture"}}
                                )["outcomes"]["routing"],"OPEN")
    def test_missing_evidence(self):
        self.assertEqual(assess({"restore":{"scope":"local","status":"PASS"}}
                                )["outcomes"]["restore"],"OPEN")
    def test_unknown_key(self):
        with self.assertRaises(ValueError): assess({"extra":{}})
    def test_invalid_status(self):
        with self.assertRaises(ValueError): assess({"routing":{"status":"DONE"}})
    def test_profile(self):
        d="sha256:"+"a"*64
        self.assertEqual(compare_profiles({"digest":d,"replicas":1,"mode":"normal"},
                           {"digest":d,"replicas":3,"mode":"normal"}),
                         {"same_artifact":True,"candidate_normal":True,"replica_delta":2})
    def test_invalid_profile(self):
        with self.assertRaises(ValueError): compare_profiles({"digest":"latest"}, {})


class CapstoneTests(unittest.TestCase):
    def test_duplicate_batch(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"db"
            import_events(p,EVENTS)
            import_events(p,EVENTS)
            self.assertEqual(tracking(p,"DEMO-001")[1]["event_id"],2)
    def test_conflicting_identity_atomic(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"db"
            import_events(p,EVENTS)
            with self.assertRaises(ValueError):
                import_events(p,[(3,"DEMO-001","delivered"),(1,"DEMO-001","delivered")])
            self.assertEqual(tracking(p,"DEMO-001")[1]["event_id"],2)
    def test_invalid_event(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                import_events(Path(folder)/"db",[(0,"DEMO-001","received")])
    def test_unknown_parcel(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"db"
            import_events(p,EVENTS)
            self.assertEqual(tracking(p,"missing")[0],404)
    def test_http_and_restore(self):
        report=run()
        self.assertEqual(report["before"],report["restored"])
        self.assertEqual(report["after"][1]["event_id"],3)
        self.assertEqual(report["gate"]["result"],"OPEN")

from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import subprocess
import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from capstone import EVENTS, import_events, get
from cluster_capstone import handler_for, observation, export_database, restore_database

class ClusterCandidateTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.src = Path(self.temp.name)/"source.db"
        self.dst = Path(self.temp.name)/"restore.db"
        import_events(self.src,EVENTS)
    def test_uninitialized(self):
        self.assertEqual(observation(self.dst)[0],503)
    def test_export_and_restore(self):
        data=export_database(self.src)
        report=restore_database(self.dst,data,hashlib.sha256(data).hexdigest())
        self.assertEqual(report["event_id"],2)
        import_events(self.src,[(3,"DEMO-001","delivered")])
        self.assertEqual(observation(self.src)[1]["event_id"],3)
        self.assertEqual(observation(self.dst)[1]["event_id"],2)
    def test_bad_hash(self):
        with self.assertRaises(ValueError): restore_database(self.dst,export_database(self.src),"bad")
        self.assertFalse(self.dst.exists())
    def test_no_overwrite(self):
        import_events(self.dst,EVENTS)
        before=self.dst.read_bytes()
        data=export_database(self.src)
        with self.assertRaises(FileExistsError): restore_database(self.dst,data,hashlib.sha256(data).hexdigest())
        self.assertEqual(before,self.dst.read_bytes())
    def test_corrupt(self):
        import sqlite3
        data=b"not sqlite"
        with self.assertRaises(sqlite3.Error): restore_database(self.dst,data,hashlib.sha256(data).hexdigest())
        self.assertFalse(self.dst.exists())
    def test_live_ready_contract(self):
        with ThreadingHTTPServer(("127.0.0.1",0),handler_for(self.dst)) as server:
            thread=threading.Thread(target=server.serve_forever);thread.start()
            try:
                base=f"http://127.0.0.1:{server.server_port}"
                self.assertEqual(get(base,"/live")[0],200)
                self.assertEqual(get(base,"/ready")[0],503)
                data=export_database(self.src)
                restore_database(self.dst,data,hashlib.sha256(data).hexdigest())
                self.assertEqual(get(base,"/ready")[0],200)
                self.assertEqual(get(base)[1]["event_id"],2)
                self.assertEqual(get(base,"/unknown")[0],404)
            finally:
                server.shutdown();thread.join()
    def test_cli_binary_transfer(self):
        script=Path(__file__).with_name("cluster_capstone.py")
        def call(db,*args,**kwargs):
            return subprocess.run([sys.executable,str(script),"--db",str(db),*args],
                                  check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,**kwargs).stdout
        data=call(self.src,"export")
        call(self.src,"advance")
        restored=json.loads(call(self.dst,"restore",hashlib.sha256(data).hexdigest(),input=data))
        self.assertEqual(restored["event_id"],2)
        self.assertEqual(observation(self.src)[1]["event_id"],3)

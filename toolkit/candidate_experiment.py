"""Exercise actual subprocess transfer plus HTTP on loopback only."""
from pathlib import Path
import hashlib, json, subprocess, sys, tempfile
from contextlib import contextmanager
from http.server import ThreadingHTTPServer
from threading import Thread
from cluster_capstone import handler_for
from capstone import get

@contextmanager
def serve(path):
    with ThreadingHTTPServer(("127.0.0.1",0),handler_for(path)) as server:
        t=Thread(target=server.serve_forever);t.start()
        try:yield f"http://127.0.0.1:{server.server_port}"
        finally:server.shutdown();t.join()

def run():
    with tempfile.TemporaryDirectory() as d:
        source=Path(d)/"source.db";target=Path(d)/"target.db"
        script=Path(__file__).with_name("cluster_capstone.py")
        def invoke(path,*args,**kw):
            return subprocess.run([sys.executable,str(script),"--db",str(path),*args],check=True,
                                  stdout=subprocess.PIPE,stderr=subprocess.PIPE,**kw).stdout
        with serve(source) as src,serve(target) as dst:
            initial=get(dst,"/ready")
            assert initial[0]==503 and get(dst,"/live")[0]==200
            invoke(source,"seed");invoke(source,"seed")
            before=get(src)
            snapshot=invoke(source,"export")
            digest=hashlib.sha256(snapshot).hexdigest()
            invoke(source,"advance")
            after=get(src)
            invoke(target,"restore",digest,input=snapshot)
            restored=get(dst)
            ready=get(dst,"/ready")
            assert before[1]["event_id"]==2 and after[1]["event_id"]==3
            assert restored==before and ready[0]==200 and get(src)==after
            return {"scope":"local subprocess and loopback HTTP; no Kubernetes",
                    "initial_target_readiness":initial,"source_before":before,"source_after":after,
                    "restored":restored,"target_ready":ready,"backup_sha256":digest,
                    "snapshot_bytes":len(snapshot)}
if __name__=="__main__":
    print(json.dumps(run(),indent=2))

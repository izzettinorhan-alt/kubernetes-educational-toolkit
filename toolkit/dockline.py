"""A small HTTP lab workload. Not a production service."""
import json
import os
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def response(path, mode, hostname):
    if path == "/live":
        return 200, {"alive": True}
    if path in ("/ready", "/startup"):
        return (200 if path == "/startup" or mode == "normal" else 503,
                {"mode": mode})
    if path == "/track":
        if mode != "normal":
            return 503, {"error": "service unavailable"}
        return 200, {"parcel": "DEMO-001", "status": "in-transit",
                     "instance": hostname}
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, body = response(self.path, self.server.mode,
                                self.server.instance)
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def make_server(host, port, mode="normal"):
    server = ThreadingHTTPServer((host, port), Handler)
    server.mode = mode
    server.instance = socket.gethostname()
    return server


if __name__ == "__main__":
    with make_server("0.0.0.0", 8080, os.getenv("MODE", "normal")) as server:
        server.serve_forever()

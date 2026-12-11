"""Tiny local HTTP endpoint (no dependencies).  python server.py   ->  http://127.0.0.1:5055

    GET /sync     start a sync in the background (picks new reels, runs the whole pipeline). 202 started / 200 already running
    GET /status   last sync state + per-video stage table
"""
import json, subprocess, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from config import *

STATE = DATA / "sync_state.json"

def state():
    return json.loads(STATE.read_text()) if STATE.exists() else {"running": False}

class H(BaseHTTPRequestHandler):
    def send(self, code, body):
        data = json.dumps(body, indent=2).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/sync"):
            if state().get("running"):
                return self.send(200, {"message": "already running", **state()})
            subprocess.Popen([sys.executable, "sync.py", "--quiet"], cwd=ROOT, start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return self.send(202, {"message": "sync started; poll /status"})
        if self.path.startswith("/status"):
            out = subprocess.run([sys.executable, "status.py"], cwd=ROOT, capture_output=True, text=True).stdout
            return self.send(200, {**state(), "videos": out.splitlines()})
        self.send(404, {"routes": ["/sync", "/status"]})

    def log_message(self, *a): pass

if __name__ == "__main__":
    print("listening on http://127.0.0.1:5055  (/sync, /status)")
    ThreadingHTTPServer(("127.0.0.1", 5055), H).serve_forever()

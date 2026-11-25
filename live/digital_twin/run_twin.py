"""
GGS digital twin launcher.

Serves the 3D digital twin page at http://localhost:8600 and forwards /api/* to the
team's FastAPI anomaly service at http://127.0.0.1:8000, so every reading shown in
the twin can be scored live by the real Isolation Forest + LSTM autoencoder.

Uses only the Python standard library. Start the API first (run_twin.bat does both).
"""
import json
import os
import sys
import urllib.error
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.realpath(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "twin.html")
API = os.environ.get("GGS_API_URL", "http://127.0.0.1:8000")
PORT = int(os.environ.get("TWIN_PORT", "8600"))

TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".json": "application/json", ".png": "image/png"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # keep the console quiet except for errors
        pass

    def _send(self, status, body, ctype):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _proxy(self, method):
        target = API + self.path[len("/api"):]
        length = int(self.headers.get("Content-Length") or 0)
        data = self.rfile.read(length) if length else None
        req = urllib.request.Request(target, data=data, method=method)
        if data is not None:
            req.add_header("Content-Type", self.headers.get("Content-Type", "application/json"))
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                self._send(r.status, r.read(), r.headers.get("Content-Type", "application/json"))
        except urllib.error.HTTPError as e:
            self._send(e.code, e.read(), e.headers.get("Content-Type", "application/json"))
        except (urllib.error.URLError, OSError) as e:
            msg = json.dumps({"detail": f"Anomaly API not reachable at {API}: {e}"}).encode()
            self._send(502, msg, "application/json")

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path.startswith("/api/"):
            return self._proxy("GET")
        if path in ("/", "/index.html"):
            path = "/twin.html"
        full = os.path.realpath(os.path.join(HERE, path.lstrip("/")))
        if not full.startswith(HERE + os.sep) or not os.path.isfile(full):
            return self._send(404, b"Not found", "text/plain")
        with open(full, "rb") as f:
            self._send(200, f.read(), TYPES.get(os.path.splitext(full)[1], "application/octet-stream"))

    def do_POST(self):
        if self.path.startswith("/api/"):
            return self._proxy("POST")
        self._send(404, b"Not found", "text/plain")


def main():
    if not os.path.isfile(PAGE):
        sys.exit(f"twin.html not found next to {__file__}")
    try:
        with urllib.request.urlopen(API + "/health", timeout=3) as r:
            h = json.load(r)
            print(f"Anomaly API: {h.get('status')} (IF loaded={h.get('if_model_loaded')}, LSTM loaded={h.get('lstm_model_loaded')})")
    except Exception:
        print(f"WARNING: anomaly API not reachable at {API}. The twin will fall back to recorded model output.")
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://localhost:{PORT}"
    print(f"Digital twin running at {url}  (close this window to stop)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

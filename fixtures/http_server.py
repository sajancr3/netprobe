"""
http_server.py — minimal HTTP server used as the functional-suite test
target for http_get() checks. Deliberately tiny (stdlib only) so it starts
in milliseconds inside a Robot Framework Suite Setup.
"""

import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass  # keep test output clean; Robot Framework captures its own logs

    def do_GET(self):
        if self.path == "/healthz":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"ok")
        elif self.path == "/error":
            self.send_response(500)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"simulated server error")
        else:
            self.send_response(404)
            self.end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9002
    bind_host = os.environ.get("NETPROBE_HOST", "127.0.0.1")
    server = HTTPServer((bind_host, port), Handler)
    print(f"http_server listening on {bind_host}:{port}")
    server.serve_forever()

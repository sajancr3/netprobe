"""
tcp_echo_server.py — minimal TCP echo server used as the functional-suite
test target. Stands in for "the server under test" in the JD's test lab.
"""

import os
import socket
import sys
import threading


def serve(host="127.0.0.1", port=9001, stop_event=None):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, port))
    server.listen(5)
    server.settimeout(0.5)

    def handle(conn):
        with conn:
            data = conn.recv(4096)
            if data:
                conn.sendall(data)

    while stop_event is None or not stop_event.is_set():
        try:
            conn, _ = server.accept()
        except socket.timeout:
            continue
        threading.Thread(target=handle, args=(conn,), daemon=True).start()
    server.close()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9001
    bind_host = os.environ.get("NETPROBE_HOST", "127.0.0.1")
    print(f"tcp_echo_server listening on {bind_host}:{port}")
    serve(host=bind_host, port=port)

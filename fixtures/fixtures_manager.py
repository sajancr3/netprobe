"""
fixtures_manager.py — Robot Framework library (module-function style, same
pattern as netprobe_lib.network_client) that starts/stops the local TCP
echo, HTTP, and mock DNS fixture servers as Suite Setup/Teardown steps.

This is what lets the functional and regression suites run standalone,
without Docker, against real (if minimal) network services.

Note: Robot Framework's class-based library loading requires the .py
filename to exactly match the class name. Module-level functions avoid
that gotcha entirely and are what network_client.py already uses, so this
module follows the same style for consistency.
"""

import os
import subprocess
import sys
import time

FIXTURES_DIR = os.path.dirname(os.path.abspath(__file__))
ROBOT_LIBRARY_SCOPE = "GLOBAL"

_procs = {}


def start_all_fixtures(tcp_port: int = 9001, http_port: int = 9002, dns_port: int = 9053):
    _start("tcp", [sys.executable, os.path.join(FIXTURES_DIR, "tcp_echo_server.py"), str(tcp_port)])
    _start("http", [sys.executable, os.path.join(FIXTURES_DIR, "http_server.py"), str(http_port)])
    _start("dns", [sys.executable, os.path.join(FIXTURES_DIR, "mock_dns_server.py"), str(dns_port)])
    time.sleep(0.5)  # let all three bind before tests start hitting them


def _start(name, cmd):
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _procs[name] = proc


def stop_all_fixtures():
    for name, proc in list(_procs.items()):
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
    _procs.clear()

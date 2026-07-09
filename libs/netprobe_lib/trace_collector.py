"""
trace_collector.py — captures packet traces and process logs around a test
window, mirroring the "deliver traces and log files" step of a real fault
triage workflow.

Live capture needs root (raw sockets via tcpdump). Without root, capture()
degrades to writing a clear placeholder file instead of failing the whole
test run, the same skip-not-crash pattern as fault_injection.py.
"""

import os
import shutil
import signal
import subprocess
import time


def _can_capture():
    if shutil.which("tcpdump") is None:
        return False, "tcpdump binary not found on PATH"
    if os.geteuid() != 0:
        return False, "packet capture requires root (raw sockets), current process is not root"
    return True, None


class Capture:
    """Context manager: starts a tcpdump capture on entry, stops it on exit.

    Usage:
        with Capture("lo", "capture.pcap") as cap:
            run_the_test()
        # cap.pcap_path exists (or cap.skipped_reason explains why not)
    """

    def __init__(self, interface, output_path, bpf_filter=""):
        self.interface = interface
        self.output_path = output_path
        self.bpf_filter = bpf_filter
        self.process = None
        self.skipped_reason = None
        self.pcap_path = None

    def __enter__(self):
        can_run, reason = _can_capture()
        if not can_run:
            self.skipped_reason = reason
            return self
        cmd = ["tcpdump", "-i", self.interface, "-w", self.output_path]
        if self.bpf_filter:
            cmd.append(self.bpf_filter)
        self.process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.3)  # give tcpdump a moment to attach before the caller starts traffic
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.process is not None:
            self.process.send_signal(signal.SIGINT)
            self.process.wait(timeout=5)
            if os.path.exists(self.output_path):
                self.pcap_path = self.output_path
        return False


def collect_container_logs(container_names, output_dir):
    """Best-effort `docker logs` collection for the given containers.

    Returns a dict of {container_name: log_path or None}. Silently no-ops
    per container if docker isn't available or the container doesn't exist,
    this is meant to run inside CI/the Docker lab, not this sandbox.
    """
    os.makedirs(output_dir, exist_ok=True)
    results = {}
    if shutil.which("docker") is None:
        for name in container_names:
            results[name] = None
        return results

    for name in container_names:
        out_path = os.path.join(output_dir, f"{name}.log")
        try:
            with open(out_path, "w") as f:
                subprocess.run(["docker", "logs", name], stdout=f, stderr=subprocess.STDOUT, timeout=10)
            results[name] = out_path
        except (subprocess.SubprocessError, OSError):
            results[name] = None
    return results

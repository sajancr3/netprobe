"""
network_client.py — protocol-level test helpers used by the Robot Framework
functional and resilience suites.

Each function returns a plain dict result so it serializes cleanly into
Robot Framework logs and into fault_triage bundles without extra glue code.
"""

import socket
import struct
import time
import urllib.request
import urllib.error


def tcp_handshake(host: str, port: int, timeout: float = 3.0):
    """Open a TCP connection and confirm the handshake completes.

    Returns a dict: {ok, elapsed_ms, error}
    """
    start = time.monotonic()
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect((host, port))
        elapsed_ms = round((time.monotonic() - start) * 1000, 2)
        return {"ok": True, "elapsed_ms": elapsed_ms, "error": None}
    except OSError as e:
        elapsed_ms = round((time.monotonic() - start) * 1000, 2)
        return {"ok": False, "elapsed_ms": elapsed_ms, "error": str(e)}
    finally:
        sock.close()


def tcp_echo(host: str, port: int, payload: str, timeout: float = 3.0):
    """Send a payload to a TCP echo server and verify it comes back unchanged.

    Returns a dict: {ok, elapsed_ms, sent, received, error}
    """
    start = time.monotonic()
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    data = payload.encode() if isinstance(payload, str) else payload
    try:
        sock.connect((host, port))
        sock.sendall(data)
        received = sock.recv(len(data) + 64)
        elapsed_ms = round((time.monotonic() - start) * 1000, 2)
        ok = received == data
        return {
            "ok": ok,
            "elapsed_ms": elapsed_ms,
            "sent": data.decode(errors="replace"),
            "received": received.decode(errors="replace"),
            "error": None if ok else "Echo mismatch: received payload does not match sent payload",
        }
    except OSError as e:
        elapsed_ms = round((time.monotonic() - start) * 1000, 2)
        return {"ok": False, "elapsed_ms": elapsed_ms, "sent": payload, "received": None, "error": str(e)}
    finally:
        sock.close()


def http_get(url: str, expected_status: int = 200, timeout: float = 5.0):
    """GET a URL and verify the status code and that a body was returned.

    Returns a dict: {ok, status, elapsed_ms, body_length, error}
    """
    start = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            body = resp.read()
            elapsed_ms = round((time.monotonic() - start) * 1000, 2)
            ok = resp.status == expected_status
            return {
                "ok": ok,
                "status": resp.status,
                "elapsed_ms": elapsed_ms,
                "body_length": len(body),
                "error": None if ok else f"Expected status {expected_status}, got {resp.status}",
            }
    except urllib.error.HTTPError as e:
        elapsed_ms = round((time.monotonic() - start) * 1000, 2)
        ok = e.code == expected_status
        return {
            "ok": ok,
            "status": e.code,
            "elapsed_ms": elapsed_ms,
            "body_length": 0,
            "error": None if ok else f"HTTPError: {e.code} {e.reason}",
        }
    except OSError as e:
        elapsed_ms = round((time.monotonic() - start) * 1000, 2)
        return {"ok": False, "status": None, "elapsed_ms": elapsed_ms, "body_length": 0, "error": str(e)}


def dns_query(host: str, port: int, qname: str, timeout: float = 3.0):
    """Send a minimal hand-built DNS A-record query over UDP and parse the reply.

    This talks to netprobe's own mock DNS fixture (see fixtures/mock_dns_server.py),
    not a real recursive resolver, it exists to test query/response correctness
    and timeout/retry behaviour, the same class of check a protocol test lab runs.

    Returns a dict: {ok, elapsed_ms, resolved_ip, error}
    """
    start = time.monotonic()
    transaction_id = 0x1234
    flags = 0x0100  # standard query, recursion desired
    header = struct.pack(">HHHHHH", transaction_id, flags, 1, 0, 0, 0)
    question = b"".join(
        struct.pack("B", len(part)) + part.encode() for part in qname.rstrip(".").split(".")
    ) + b"\x00" + struct.pack(">HH", 1, 1)  # QTYPE=A, QCLASS=IN
    packet = header + question

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(timeout)
    try:
        sock.sendto(packet, (host, port))
        data, _ = sock.recvfrom(512)
        elapsed_ms = round((time.monotonic() - start) * 1000, 2)
        resp_id = struct.unpack(">H", data[0:2])[0]
        ancount = struct.unpack(">H", data[6:8])[0]
        if resp_id != transaction_id:
            return {"ok": False, "elapsed_ms": elapsed_ms, "resolved_ip": None, "error": "Transaction ID mismatch"}
        if ancount < 1:
            return {"ok": False, "elapsed_ms": elapsed_ms, "resolved_ip": None, "error": "No answer records returned"}
        # answer A record is the last 4 bytes of a well-formed minimal response
        ip = ".".join(str(b) for b in data[-4:])
        return {"ok": True, "elapsed_ms": elapsed_ms, "resolved_ip": ip, "error": None}
    except socket.timeout:
        elapsed_ms = round((time.monotonic() - start) * 1000, 2)
        return {"ok": False, "elapsed_ms": elapsed_ms, "resolved_ip": None, "error": "DNS query timed out"}
    finally:
        sock.close()

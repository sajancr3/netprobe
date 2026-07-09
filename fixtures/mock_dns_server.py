"""
mock_dns_server.py — minimal UDP DNS responder used as the functional-suite
test target for dns_query() checks. Answers every A-record query with a
fixed IP so the test validates query/response framing correctness (matching
transaction ID, non-empty answer section), not real-world resolution.
"""

import os
import socket
import struct
import sys

ANSWER_IP = "10.99.0.42"


def build_response(query):
    transaction_id = query[0:2]
    flags = struct.pack(">H", 0x8180)  # standard response, no error
    qdcount = struct.pack(">H", 1)
    ancount = struct.pack(">H", 1)
    nscount = struct.pack(">H", 0)
    arcount = struct.pack(">H", 0)
    header = transaction_id + flags + qdcount + ancount + nscount + arcount

    # echo the question section back unchanged
    question_end = query.index(b"\x00", 12) + 5  # end of qname + QTYPE + QCLASS
    question = query[12:question_end]

    # answer: pointer to question name (0xC00C), TYPE A, CLASS IN, TTL, RDLENGTH, RDATA
    answer = struct.pack(">H", 0xC00C) + struct.pack(">HH", 1, 1) + struct.pack(">I", 60) + struct.pack(">H", 4)
    answer += bytes(int(octet) for octet in ANSWER_IP.split("."))

    return header + question + answer


def serve(host="127.0.0.1", port=9053):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((host, port))
    print(f"mock_dns_server listening on {host}:{port} (answers every query with {ANSWER_IP})")
    while True:
        data, addr = sock.recvfrom(512)
        try:
            response = build_response(data)
            sock.sendto(response, addr)
        except (struct.error, IndexError, ValueError):
            continue  # malformed query, drop silently like a real resolver under load


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9053
    bind_host = os.environ.get("NETPROBE_HOST", "127.0.0.1")
    serve(host=bind_host, port=port)

#!/bin/sh
# The router container sits between client_net and server_net and forwards
# traffic between them. tc netem (packet loss/delay/jitter) gets applied to
# its server-facing interface (eth1, the server_net side) from the test
# suite or CI, so injected faults affect the whole path exactly once,
# rather than needing netem on both client and server.
set -e

echo 1 > /proc/sys/net/ipv4/ip_forward

echo "netprobe router up, ip_forward enabled, interfaces:"
ip -4 addr show

# Keep the container alive so `docker exec router tc ...` can be run
# against it for the resilience suite.
tail -f /dev/null

#!/bin/sh
# Routes client_net -> server_net traffic via the router container, then
# runs the full Robot Framework suite (functional + regression) against the
# "server" container over that path. Resilience tests are run separately
# against the router with tc netem applied, see README.md "Running the
# Docker lab" for the exact commands.
set -e

SERVER_NET_CIDR="${SERVER_NET_CIDR:-10.60.2.0/24}"
ROUTER_IP="${ROUTER_IP:-10.60.1.254}"

ip route add "$SERVER_NET_CIDR" via "$ROUTER_IP" || true

echo "netprobe client container up, route to server_net via router:"
ip route show

robot \
    --outputdir /netprobe/reports \
    --variable TCP_HOST:server \
    --variable HTTP_BASE:http://server:9002 \
    --variable DNS_HOST:server \
    --variable USE_LOCAL_FIXTURES:False \
    /netprobe/robot/functional/ /netprobe/robot/regression/

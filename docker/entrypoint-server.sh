#!/bin/sh
# Starts all three fixture services and keeps the container alive.
# NETPROBE_HOST=0.0.0.0 (set in docker-compose.yml) so the client and
# router containers can reach these services over the docker network.
set -e

python3 /app/tcp_echo_server.py 9001 &
python3 /app/http_server.py 9002 &
python3 /app/mock_dns_server.py 9053 &

echo "netprobe server container up: tcp=9001 http=9002 dns=9053/udp"
wait

# Architecture

## Two ways to run the suite

**Local (no Docker, what was actually executed to validate this project):**

```
Robot Framework
      |
      v
fixtures_manager.py  ── spawns 3 local processes on 127.0.0.1
      |
      +── tcp_echo_server.py   (port 9001)
      +── http_server.py       (port 9002)
      +── mock_dns_server.py   (port 9053/udp)
```

Functional and regression suites run against these directly. Fast, no root, no Docker, this is the mode CI's `functional-and-regression` job uses too.

**Docker lab (the "real equipment environment" topology):**

```
┌──────────┐  client_net    ┌──────────┐   server_net    ┌──────────┐
│  client  │───10.60.1.0/24─│  router  │───10.60.2.0/24──│  server  │
│          │                │          │                 │          │
│ robot +  │  route via     │ ip_forward=1                │ tcp/http │
│ netprobe │  10.60.1.254   │ tc netem applied here        │ /dns     │
│ _lib     │                │ (NET_ADMIN)                  │ fixtures │
└──────────┘                └──────────┘                 └──────────┘
```

Client traffic to the server subnet is explicitly routed through the router container, so any fault injected on the router's server-facing interface affects the whole client-to-server path exactly once, the same principle as inserting an impairment device between two pieces of real lab equipment.

## Why two modes

A recruiter or interviewer should be able to clone this and get a real pass/fail result in under a minute (`pip install -r requirements.txt && robot robot/functional/`), without needing Docker installed. The Docker lab is the "closer to production" mode for when you want to demonstrate the full routed topology and CI's `docker-lab` job.

## Fault triage flow

```
Test fails
    |
    v
fault_triage.bundle_failure()
    |
    +── writes result.json (raw test result)
    +── copies in pcap if trace_collector captured one (needs root)
    +── copies in any extra logs passed in
    +── classifies the error against known patterns
    +── writes fault-report.md (pre-analysis + evidence index)
    |
    v
reports/fault-reports/<test-name>-<timestamp>/
    |
    v (optional, CI only, needs GITHUB_TOKEN)
github_issue_filer.file_issue_from_bundle()  ── files a GitHub Issue with the report body
```

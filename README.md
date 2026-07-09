# NetProbe: Protocol-Level Test Automation & Fault Triage Framework

A Robot Framework + Python test automation project built around one specific gap: proving hands-on test-case design, test automation, and fault-triage skill using the exact tooling named in a real job posting (Nokia, Test Engineer - Space Networks, Job ID 31946), without fabricating telecom/RF experience that isn't real.

## What this proves, mapped directly to the job description

| Posting asks for | This project demonstrates |
|---|---|
| "Design test cases and test scenarios based on requirements specifications" | 8 functional test cases across TCP, HTTP, and DNS, each with a documented spec-vs-actual assertion |
| "Automate test cases for regression tests to ensure high product quality" | A dedicated regression suite (`robot/regression/`) plus GitHub Actions CI running it on every push |
| "Integrate and verify features in a customer-close, end-to-end test lab with real equipment environment" | A routed 3-container Docker lab (client -> router -> server), not just tests against localhost |
| "Trouble-shoot SW bugs by proper pre-analysis of the faults, deliver traces and log files" | `fault_triage.py` auto-bundles evidence and a classified pre-analysis on every failure |
| Python, Robot Framework, Linux, GIT, Jira | Used throughout; GitHub Issues stands in for Jira, see `github_issue_filer.py` |

See `docs/fault-injection-methodology.md` for the honest explanation of what the fault-injection profiles do and do not simulate.

## Actually run, not just written

This was validated for real in the environment it was built in:

```
9 tests, 9 passed, 0 failed   (functional + regression suites, against local fixture servers)
3 tests, 0 passed, 0 failed, 3 skipped   (resilience suite, SKIP with reason: no root available)
```

The resilience suite's SKIP is intentional and correct: `tc netem` requires root, which this build environment didn't have. It runs for real on GitHub Actions (root available) and inside the Docker lab's router container (`cap_add: NET_ADMIN`), see `.github/workflows/regression.yml`.

The Docker lab (3-container routed topology) was written and reviewed but not run in this environment, no Docker available, see `docs/architecture.md`. Run `make lab-up` on a Docker-capable machine to bring it up.

## Quick start

```bash
pip install -r requirements.txt
robot robot/functional/ robot/regression/          # or: make test
```

For the resilience suite (needs root):

```bash
sudo -E python -m robot --outputdir reports/resilience robot/resilience/
```

For the full routed Docker lab:

```bash
make lab-up      # builds and runs client, router, server containers
make lab-down    # tears it down
```

## Structure

```
netprobe/
  libs/netprobe_lib/     # network_client, fault_injection, trace_collector, fault_triage, github_issue_filer
  fixtures/               # local TCP/HTTP/DNS test targets + fixtures_manager (Suite Setup/Teardown)
  robot/
    functional/           # per-protocol test cases
    regression/           # one end-to-end smoke test, the CI gate
    resilience/            # same tests re-run under injected packet loss/latency/jitter
    resources/            # shared Robot keywords wrapping the Python libs
  docker/                 # 3-container client/router/server lab (Docker Compose)
  .github/workflows/      # CI: functional+regression, resilience, and docker-lab jobs
  docs/                   # architecture.md, fault-injection-methodology.md
```

## Technology Stack

Python 3.12, Robot Framework, Linux (`tc`, `tcpdump`), Docker Compose, GitHub Actions, GitHub Issues API (Jira-equivalent ticket filing).

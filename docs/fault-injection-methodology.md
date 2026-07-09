# Fault Injection Methodology

## What this is, and what it honestly is not

This project does not simulate RF propagation, 3GPP signaling, or LTE/5G radio conditions. It injects packet loss, added latency, and jitter at the IP layer using Linux `tc netem`, and tests whether TCP/HTTP/DNS behavior degrades gracefully or fails cleanly under those conditions.

The reason this is still directly relevant: whatever causes a degraded link, RF fade on a satellite hop, a congested cell, a failing amplifier, it shows up at the IP layer as exactly this: increased loss, increased and more variable latency. A test engineer validating end-to-end behavior over a real RAN/NTN link is fundamentally asking the same question this project asks: does the protocol stack retry correctly, time out sensibly, and fail in a way that produces a diagnosable trace, rather than hanging or silently corrupting data.

## Profiles

Three named profiles in `libs/netprobe_lib/fault_injection.py`, chosen to correspond to recognizable real-world conditions rather than arbitrary numbers:

| Profile | Loss | Delay | Jitter | Models |
|---|---|---|---|---|
| `light_fade` | 1% | 40ms | 10ms | A satellite link under light rain fade, mild degradation, connections should barely notice |
| `congested_edge` | 5% | 150ms | 40ms | A congested cell edge, connections succeed but visibly slower |
| `severe_outage` | 25% | 400ms | 100ms | Near-total link failure, used to test that failures are clean and diagnosable, not that the connection magically succeeds |

## What "clean failure" means here

The `severe_outage` test case does not assert success. It asserts that when the connection does fail, `fault_triage.bundle_failure` produces a complete, readable report: what was attempted, what error came back, an automated first-pass classification, and every piece of evidence that was available to collect. That is the actual skill being demonstrated, not making a bad link work, but making sure a bad link produces a diagnosable failure instead of a silent one.

## Where this actually runs

`tc netem` requires root / `CAP_NET_ADMIN`. It does not run in most local dev shells or the sandbox this project was built in, the resilience suite SKIPs there with a clear reason rather than reporting a false pass or crashing. It does run:

- On GitHub Actions ubuntu runners (they have root), see `.github/workflows/regression.yml`'s `resilience` job
- Inside the Docker lab's `router` container (started with `cap_add: NET_ADMIN`)
- On any machine or VM where you run the suite as root

## Talking points for an interview

- "I didn't have RF test equipment to validate against, so I built the closest honest analog: netem-based link impairment at the IP layer, and designed the profiles around named real-world scenarios instead of arbitrary percentages."
- "The severe_outage test case is deliberately designed to fail. What it actually validates is that the failure produces a complete, classified fault-report bundle, the pre-analysis step your posting describes."
- "Fault injection needs root, so I built it to SKIP with a clear reason when unavailable rather than silently passing or crashing the suite, that's the same discipline as not shipping a test that lies about its own coverage."

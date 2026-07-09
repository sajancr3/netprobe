"""
fault_triage.py — on a test failure, bundles whatever evidence is available
(pcap, container logs, the test's own result dict) into a timestamped
fault-report folder with a markdown pre-analysis, the deliverable the Nokia
posting describes as "trouble-shoot SW bugs by proper pre-analysis of the
faults, deliver traces and log files."

Module-function style (see fixtures_manager.py for why): Robot Framework
auto-discovers every public function here as a keyword, e.g.
`bundle_failure` becomes the keyword `Bundle Failure`.
"""

import datetime
import json
import os
import shutil

ROBOT_LIBRARY_SCOPE = "GLOBAL"

CLASSIFICATION_RULES = [
    ("timeout", "Likely link degradation or an unresponsive endpoint. Check fault_injection profile in effect and target process health."),
    ("mismatch", "Response payload/state does not match expectation. Likely a logic or serialization bug in the target service, not a network fault."),
    ("refused", "Target process is not listening on the expected port. Check the service under test actually started."),
    ("transaction id mismatch", "Protocol framing bug: response does not correspond to the request that was sent."),
    ("no answer records", "Target responded but returned no usable data. Check the mock/service's response-building logic."),
]


def _classify(error_text):
    if not error_text:
        return "No error text captured, manual review required."
    lowered = error_text.lower()
    for keyword, hypothesis in CLASSIFICATION_RULES:
        if keyword in lowered:
            return hypothesis
    return "No matching heuristic. Manual review required, see raw error text below."


def bundle_failure(test_name, result_dict, reports_dir="reports", pcap_path=None, extra_logs=None):
    """Write a fault-report bundle for a failed test.

    `result_dict` is whatever dict one of the network_client functions
    returned (must contain at least 'ok' and 'error'). Returns the path
    to the bundle directory.
    """
    timestamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    safe_name = test_name.replace(" ", "_").replace("/", "_")
    bundle_dir = os.path.join(reports_dir, "fault-reports", f"{safe_name}-{timestamp}")
    os.makedirs(bundle_dir, exist_ok=True)

    with open(os.path.join(bundle_dir, "result.json"), "w") as f:
        json.dump(result_dict, f, indent=2, default=str)

    if pcap_path and os.path.exists(pcap_path):
        shutil.copy(pcap_path, os.path.join(bundle_dir, os.path.basename(pcap_path)))

    collected_logs = []
    if extra_logs:
        for log_path in extra_logs:
            if log_path and os.path.exists(log_path):
                dest = os.path.join(bundle_dir, os.path.basename(log_path))
                shutil.copy(log_path, dest)
                collected_logs.append(os.path.basename(log_path))

    error_text = result_dict.get("error") if isinstance(result_dict, dict) else str(result_dict)
    hypothesis = _classify(error_text)

    report_md = f"""# Fault Report: {test_name}

**Timestamp (UTC):** {timestamp}
**Test result:** {"PASS" if isinstance(result_dict, dict) and result_dict.get("ok") else "FAIL"}

## Observed error

```
{error_text}
```

## Pre-analysis (automated heuristic, verify before filing upstream)

{hypothesis}

## Evidence collected

- Result payload: `result.json`
- Packet capture: `{os.path.basename(pcap_path) if pcap_path and os.path.exists(pcap_path) else "not captured (requires root, see trace_collector.py)"}`
- Additional logs: {", ".join(collected_logs) if collected_logs else "none collected"}

## Raw result

```json
{json.dumps(result_dict, indent=2, default=str)}
```
"""
    report_path = os.path.join(bundle_dir, "fault-report.md")
    with open(report_path, "w") as f:
        f.write(report_md)

    return bundle_dir

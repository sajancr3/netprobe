"""
fault_injection.py — wraps Linux `tc netem` to inject packet loss, latency,
and jitter on a network interface, the same class of degraded-link condition
a telecom test lab validates protocol behaviour against, just applied at the
IP layer instead of over RF.

Requires root / CAP_NET_ADMIN. If that is not available (e.g. a CI runner
without privileges, or this sandbox), every function returns a clearly
marked "skipped" result instead of raising, so the resilience suite reports
SKIP rather than a confusing error.
"""

import os
import shutil
import subprocess


def _can_run_tc():
    if shutil.which("tc") is None:
        return False, "tc binary not found on PATH"
    if os.geteuid() != 0:
        return False, "tc netem requires root / CAP_NET_ADMIN, current process is not root"
    return True, None


def _run(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr


def apply_netem(interface: str, loss_pct: int = 0, delay_ms: int = 0, jitter_ms: int = 0):
    """Apply a netem qdisc to `interface` with the given loss/delay/jitter.

    Returns a dict: {applied, skipped_reason, command, stderr}
    """
    can_run, reason = _can_run_tc()
    if not can_run:
        return {"applied": False, "skipped_reason": reason, "command": None, "stderr": None}

    args = ["tc", "qdisc", "add", "dev", interface, "root", "netem"]
    if loss_pct:
        args += ["loss", f"{loss_pct}%"]
    if delay_ms:
        args += ["delay", f"{delay_ms}ms"]
        if jitter_ms:
            args += [f"{jitter_ms}ms"]

    code, _, stderr = _run(args)
    return {
        "applied": code == 0,
        "skipped_reason": None if code == 0 else f"tc exited {code}",
        "command": " ".join(args),
        "stderr": stderr.strip() if stderr else None,
    }


def clear_netem(interface: str):
    """Remove any netem qdisc previously applied to `interface`."""
    can_run, reason = _can_run_tc()
    if not can_run:
        return {"applied": False, "skipped_reason": reason, "command": None, "stderr": None}

    args = ["tc", "qdisc", "del", "dev", interface, "root"]
    code, _, stderr = _run(args)
    return {
        "applied": code == 0,
        "skipped_reason": None if code == 0 else f"tc exited {code} (may simply mean no qdisc was present)",
        "command": " ".join(args),
        "stderr": stderr.strip() if stderr else None,
    }


# Preset profiles matching the kind of degraded-link scenarios a RAN/NTN test
# plan would enumerate: a satellite link under light rain fade, a congested
# cell edge, and a near-total outage used to test retry/backoff behaviour.
PROFILES = {
    "clean":          {"loss_pct": 0,   "delay_ms": 0,   "jitter_ms": 0},
    "light_fade":     {"loss_pct": 1,   "delay_ms": 40,  "jitter_ms": 10},
    "congested_edge": {"loss_pct": 5,   "delay_ms": 150, "jitter_ms": 40},
    "severe_outage":  {"loss_pct": 25,  "delay_ms": 400, "jitter_ms": 100},
}


def apply_profile(interface: str, profile_name: str):
    if profile_name not in PROFILES:
        raise ValueError(f"Unknown profile '{profile_name}', choose from {list(PROFILES)}")
    return apply_netem(interface, **PROFILES[profile_name])

"""
github_issue_filer.py — optionally files a GitHub Issue from a fault-report
bundle, standing in for the Jira ticket-filing step of a real fault triage
workflow (no Jira instance available for this portfolio project, GitHub
Issues on the same repo is the closest honest equivalent).

Only activates if GITHUB_TOKEN and GITHUB_REPOSITORY env vars are set (the
same opt-in pattern as DEMO_MODE on the Entra ID project: never required to
run the test suite, only used when CI explicitly wants ticket filing).
"""

import os
import urllib.request
import urllib.error
import json


def file_issue_from_bundle(bundle_dir, test_name):
    """Read fault-report.md from `bundle_dir` and open a GitHub Issue with it.

    Returns a dict: {filed, url, skipped_reason}
    """
    token = os.environ.get("GITHUB_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")  # "owner/repo", GitHub Actions sets this automatically
    if not token or not repo:
        return {"filed": False, "url": None, "skipped_reason": "GITHUB_TOKEN/GITHUB_REPOSITORY not set, ticket filing is opt-in"}

    report_path = os.path.join(bundle_dir, "fault-report.md")
    if not os.path.exists(report_path):
        return {"filed": False, "url": None, "skipped_reason": f"No fault-report.md found in {bundle_dir}"}

    with open(report_path) as f:
        body = f.read()

    payload = json.dumps({
        "title": f"[NetProbe] Test failure: {test_name}",
        "body": body,
        "labels": ["netprobe-auto-filed", "test-failure"],
    }).encode()

    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/issues",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "netprobe-fault-triage",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
            return {"filed": True, "url": data.get("html_url"), "skipped_reason": None}
    except urllib.error.HTTPError as e:
        return {"filed": False, "url": None, "skipped_reason": f"GitHub API error {e.code}: {e.reason}"}
    except OSError as e:
        return {"filed": False, "url": None, "skipped_reason": str(e)}

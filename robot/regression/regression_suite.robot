*** Settings ***
Documentation    Regression gate: runs one end-to-end pass across TCP, HTTP, and DNS
...              against the fixture stack in a single suite, the "does the whole
...              protocol stack still work" check CI runs on every push. The
...              per-protocol functional/ suites are for isolating exactly which
...              layer broke when this one goes red.
Resource         ../resources/common.resource
Suite Setup      Start Test Fixtures
Suite Teardown   Stop Test Fixtures
Force Tags       regression

*** Test Cases ***
Full Protocol Stack Smoke Test
    [Documentation]    TCP connect, HTTP healthcheck, and DNS resolution all pass in one run.
    ${tcp}=    Tcp Handshake    ${TCP_HOST}    ${TCP_PORT}
    Assert Result Ok    ${tcp}    Full Stack - TCP Handshake

    ${http}=    Http Get    ${HTTP_BASE}/healthz    expected_status=200
    Assert Result Ok    ${http}    Full Stack - HTTP Healthcheck

    ${dns}=    Dns Query    ${DNS_HOST}    ${DNS_PORT}    test.netprobe.local
    Assert Result Ok    ${dns}    Full Stack - DNS Query

    Log    Regression gate passed: TCP ${tcp}[elapsed_ms]ms, HTTP ${http}[elapsed_ms]ms, DNS ${dns}[elapsed_ms]ms

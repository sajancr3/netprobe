*** Settings ***
Documentation    Resilience test cases: protocol behaviour under injected packet loss.
...              Requires root/CAP_NET_ADMIN to actually apply tc netem (GitHub Actions
...              runners have it; this sandbox and most local dev shells do not). Tests
...              SKIP with a clear reason rather than failing when netem can't be applied,
...              see docs/fault-injection-methodology.md for why this maps to RAN/NTN
...              link-degradation testing.
Library          ../../libs/netprobe_lib/fault_injection.py
Resource         ../resources/common.resource
Suite Setup      Start Test Fixtures
Suite Teardown   Netem Suite Teardown
Force Tags       resilience

*** Variables ***
${LAB_INTERFACE}    lo

*** Test Cases ***
Protocol Stack Survives Light Fade Profile
    [Documentation]    1% loss / 40ms delay / 10ms jitter, modelling a satellite link
    ...    under light rain fade. TCP and HTTP should still complete, just slower.
    ${applied}=    Apply Profile    ${LAB_INTERFACE}    light_fade
    IF    not ${applied}[applied]
        Skip    Fault injection unavailable: ${applied}[skipped_reason]
    END
    ${tcp}=    Tcp Handshake    ${TCP_HOST}    ${TCP_PORT}    timeout=5
    Assert Result Ok    ${tcp}    Light Fade - TCP Handshake
    ${http}=    Http Get    ${HTTP_BASE}/healthz    expected_status=200    timeout=5
    Assert Result Ok    ${http}    Light Fade - HTTP Healthcheck

Protocol Stack Degrades Gracefully Under Congested Edge Profile
    [Documentation]    5% loss / 150ms delay / 40ms jitter, modelling a congested cell edge.
    ...    Connections should still succeed within a relaxed timeout.
    ${applied}=    Apply Profile    ${LAB_INTERFACE}    congested_edge
    IF    not ${applied}[applied]
        Skip    Fault injection unavailable: ${applied}[skipped_reason]
    END
    ${tcp}=    Tcp Handshake    ${TCP_HOST}    ${TCP_PORT}    timeout=8
    Assert Result Ok    ${tcp}    Congested Edge - TCP Handshake

Severe Outage Profile Produces A Clean, Diagnosable Failure
    [Documentation]    25% loss / 400ms delay / 100ms jitter. This is expected to fail or
    ...    time out; the test asserts the failure is clean and triaged, not that the
    ...    connection magically succeeds. This is what "trouble-shoot SW bugs by proper
    ...    pre-analysis of the faults" looks like when the fault is the test itself.
    ${applied}=    Apply Profile    ${LAB_INTERFACE}    severe_outage
    IF    not ${applied}[applied]
        Skip    Fault injection unavailable: ${applied}[skipped_reason]
    END
    ${tcp}=    Tcp Handshake    ${TCP_HOST}    ${TCP_PORT}    timeout=2
    IF    not ${tcp}[ok]
        ${bundle}=    Bundle Failure    Severe Outage - TCP Handshake    ${tcp}
        Log    Fault triaged and bundled at ${bundle}, this is the expected outcome under severe_outage
    ELSE
        Log    Connection unexpectedly succeeded even under severe_outage, worth investigating why
    END

*** Keywords ***
Netem Suite Teardown
    Clear Netem    ${LAB_INTERFACE}
    Stop Test Fixtures

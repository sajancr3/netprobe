*** Settings ***
Documentation    Functional test cases: TCP connection establishment and echo correctness.
Resource         ../resources/common.resource
Suite Setup      Start Test Fixtures
Suite Teardown   Stop Test Fixtures

*** Test Cases ***
TCP Handshake Completes Within Timeout
    [Documentation]    Verifies a TCP connection to the target service establishes successfully.
    ${result}=    Tcp Handshake    ${TCP_HOST}    ${TCP_PORT}
    Assert Result Ok    ${result}    TCP Handshake Completes Within Timeout
    Should Be True    ${result}[elapsed_ms] < 1000    msg=Handshake took longer than 1000ms: ${result}[elapsed_ms]ms

TCP Echo Returns Payload Unchanged
    [Documentation]    Verifies data sent to the echo service is returned byte-for-byte.
    ${result}=    Tcp Echo    ${TCP_HOST}    ${TCP_PORT}    payload=netprobe-integrity-check-001
    Assert Result Ok    ${result}    TCP Echo Returns Payload Unchanged

TCP Handshake Fails Cleanly Against A Closed Port
    [Documentation]    Negative test: connecting to a port nothing is listening on should fail
    ...    with a clear connection-refused error, not hang or crash the test runner.
    ${result}=    Tcp Handshake    ${TCP_HOST}    59999    timeout=1
    Should Be Equal As Strings    ${result}[ok]    False
    Should Contain    ${result}[error]    refused

*** Settings ***
Documentation    Functional test cases: DNS query/response framing correctness.
Resource         ../resources/common.resource
Suite Setup      Start Test Fixtures
Suite Teardown   Stop Test Fixtures

*** Test Cases ***
DNS Query Resolves With Matching Transaction ID
    [Documentation]    Verifies a hand-built DNS A-record query gets a response whose
    ...    transaction ID matches the request and contains at least one answer record.
    ${result}=    Dns Query    ${DNS_HOST}    ${DNS_PORT}    test.netprobe.local
    Assert Result Ok    ${result}    DNS Query Resolves With Matching Transaction ID
    Should Be Equal As Strings    ${result}[resolved_ip]    10.99.0.42

DNS Query Against A Non-Listening Port Times Out Cleanly
    [Documentation]    Negative test: querying a port with no DNS responder should time out
    ...    with a clear error rather than hanging the suite indefinitely.
    ${result}=    Dns Query    ${DNS_HOST}    59998    test.netprobe.local    timeout=1
    Should Be Equal As Strings    ${result}[ok]    False
    Should Be Equal As Strings    ${result}[error]    DNS query timed out

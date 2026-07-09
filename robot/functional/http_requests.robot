*** Settings ***
Documentation    Functional test cases: HTTP request/response correctness.
Resource         ../resources/common.resource
Suite Setup      Start Test Fixtures
Suite Teardown   Stop Test Fixtures

*** Test Cases ***
Health Endpoint Returns 200
    [Documentation]    Verifies the standard healthcheck path returns 200 with a non-empty body.
    ${result}=    Http Get    ${HTTP_BASE}/healthz    expected_status=200
    Assert Result Ok    ${result}    Health Endpoint Returns 200
    Should Be True    ${result}[body_length] > 0

Error Endpoint Returns 500 As Designed
    [Documentation]    Verifies a deliberately-failing endpoint reports 500, exercising the
    ...    negative-path assertion logic the resilience suite depends on.
    ${result}=    Http Get    ${HTTP_BASE}/error    expected_status=500
    Assert Result Ok    ${result}    Error Endpoint Returns 500 As Designed

Requesting An Undefined Route Fails The Test As Expected
    [Documentation]    Confirms the framework correctly flags a status mismatch as a failure,
    ...    and that the fault-triage bundle gets written for it.
    ${result}=    Http Get    ${HTTP_BASE}/this-route-does-not-exist    expected_status=200
    Should Be Equal As Strings    ${result}[ok]    False
    Bundle Failure    Requesting An Undefined Route    ${result}

*** Settings ***
Library    ../../fixtures/fixtures_manager.py
Library    ../../libs/netprobe_lib/network_client.py
Library    ../../libs/netprobe_lib/fault_triage.py

*** Variables ***
${TCP_HOST}             127.0.0.1
${TCP_PORT}             9001
${HTTP_BASE}            http://127.0.0.1:9002
${DNS_HOST}             127.0.0.1
${DNS_PORT}             9053
# Set to False (via --variable USE_LOCAL_FIXTURES:False) when running against
# the Docker Compose lab's separate "server" container, which already runs
# these same three services, no point spawning a second local copy.
${USE_LOCAL_FIXTURES}    True

*** Keywords ***
Start Test Fixtures
    IF    ${USE_LOCAL_FIXTURES}
        Start All Fixtures    tcp_port=${TCP_PORT}    http_port=9002    dns_port=${DNS_PORT}
    ELSE
        Log    Skipping local fixture startup, using the remote target at ${TCP_HOST}
    END

Stop Test Fixtures
    IF    ${USE_LOCAL_FIXTURES}
        Stop All Fixtures
    END

Assert Result Ok
    [Arguments]    ${result}    ${test_name}
    IF    not ${result}[ok]
        Bundle Failure    ${test_name}    ${result}
    END
    Should Be True    ${result}[ok]    msg=${result}[error]

from pytest_bdd import scenarios, given, when, then, parsers
from cpu import is_high_cpu

scenarios("monitor.feature")


@given(parsers.parse("CPU utilization is {cpu:d}"), target_fixture="cpu_value")
def given_cpu(cpu):
    return cpu


@when("CPU utilization is evaluated", target_fixture="alert_status")
def evaluate_cpu(cpu_value):
    return "active" if is_high_cpu(cpu_value) else "inactive"


@then(parsers.parse('the alert should be "{expected}"'))
def verify_alert(alert_status, expected):
    assert alert_status == expected

Feature: CPU Monitoring

  Scenario: Normal CPU utilization
    Given CPU utilization is 79
    When CPU utilization is evaluated
    Then the alert should be "inactive"

  Scenario: CPU at threshold
    Given CPU utilization is 80
    When CPU utilization is evaluated
    Then the alert should be "active"

  Scenario: High CPU utilization
    Given CPU utilization is 85
    When CPU utilization is evaluated
    Then the alert should be "active"

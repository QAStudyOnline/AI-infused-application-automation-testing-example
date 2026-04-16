@smoke @system
Feature: Service Health and Model Discovery
  As a QA engineer
  I want to verify that the LLM agent service is healthy and operational
  So that I can be confident the service is ready for testing

  Scenario: Health endpoint returns OK when LLM is reachable
    When I check the service health
    Then the status should be "ok"
    And the LLM should be reachable

  Scenario: Health endpoint returns status field
    When I check the service health
    Then the health status should not be empty

  Scenario: List available models
    When I request the list of models
    Then the response should contain at least 1 model

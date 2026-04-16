@weather @tool-calling
Feature: Weather Tool Integration
  As a user
  I want to ask the AI agent about weather and clothing recommendations
  So that I can dress appropriately for the weather conditions

  Background:
    Given the conversation history is cleared for chat "weather-e2e"

  Scenario: Weather recommendation for a city
    When I send message "What should I wear in Kyiv today?" to chat "weather-e2e"
    Then I should receive a non-empty response
    And the response should mention weather-related clothing
    And the response should reference "Kyiv"

  Scenario: Weather query for another city
    When I send message "What clothes do I need for a trip to London today?" to chat "weather-e2e"
    Then I should receive a non-empty response
    And the response should reference "London"

  Scenario: Temperature-aware response
    When I send message "Is it cold in Berlin right now? What should I wear?" to chat "weather-e2e"
    Then I should receive a non-empty response
    And the response should mention weather-related clothing

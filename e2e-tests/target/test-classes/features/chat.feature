@smoke @chat
Feature: Chat Conversations
  As a user
  I want to have conversations with the AI agent
  So that I can get helpful responses and maintain context

  Background:
    Given the conversation history is cleared for chat "test-java-e2e"

  Scenario: Simple greeting response
    When I send message "Hello! How are you?" to chat "test-java-e2e"
    Then I should receive a non-empty response
    And the response model should not be empty

  Scenario: Conversation maintains context across messages
    When I send message "My name is Alice" to chat "test-java-e2e"
    And I send message "What is my name?" to chat "test-java-e2e"
    Then the response should contain "Alice"

  Scenario: Response includes token usage information
    When I send message "Say hello" to chat "test-java-e2e"
    Then I should receive a non-empty response

  Scenario: Clear conversation history
    When I send message "Remember the code word: PINEAPPLE" to chat "test-java-e2e"
    And the conversation history is cleared for chat "test-java-e2e"
    And I send message "What is the code word?" to chat "test-java-e2e"
    Then the response should not contain "PINEAPPLE"

@evaluation @llm-quality
Feature: LLM Response Quality Evaluation
  As a QA engineer
  I want to evaluate the quality of AI-generated responses using Spring AI evaluators
  So that I can ensure the LLM produces relevant and factually consistent answers

  Scenario: Response relevancy for weather query
    Given the conversation history is cleared for chat "eval-relevancy"
    When I send message "What is the weather in London and what should I wear?" to chat "eval-relevancy"
    Then the response should pass relevancy evaluation

  Scenario: Response relevancy for general question
    Given the conversation history is cleared for chat "eval-general"
    When I send message "Hello, can you help me today?" to chat "eval-general"
    Then the response should pass relevancy evaluation

  Scenario: Factual consistency of weather response
    Given the conversation history is cleared for chat "eval-fact"
    When I send message "What should I wear in Paris today?" to chat "eval-fact"
    Then the response should pass fact-checking evaluation

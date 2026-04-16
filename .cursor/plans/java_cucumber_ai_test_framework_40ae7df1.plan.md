---
name: Java Cucumber AI Test Framework
overview: Design a Java/Maven/Spring AI/Cucumber BDD acceptance test framework with Allure reporting that tests the existing Python llm-agent-service API, with Spring profiles for switching between OpenAI and local Lemonade LLM.
todos:
  - id: scaffold-maven
    content: Create e2e-tests/pom.xml with Spring Boot 3.4, Spring AI 1.0, Cucumber 7, Allure 2, JUnit Platform dependencies
    status: completed
  - id: config-profiles
    content: Create application.yml, application-openai.yml, application-local-llm.yml with dual LLM profile support
    status: completed
  - id: dto-records
    content: Create Java record DTOs matching the OpenAPI schemas (ChatRequest, ChatResponse, ClearRequest, etc.)
    status: completed
  - id: api-client
    content: Create LlmAgentApiClient using Spring RestClient to call all 4 llm-agent-service endpoints
    status: completed
  - id: spring-config
    content: Create TestConfig.java with @CucumberContextConfiguration + @SpringBootTest, LlmAgentProperties, ScenarioContext
    status: completed
  - id: feature-files
    content: "Create 4 Cucumber .feature files: health, chat, chat_weather, llm_quality"
    status: completed
  - id: step-definitions
    content: "Create step definition classes: HealthSteps, ChatSteps, ClearSteps, EvaluationSteps with Spring AI evaluators"
    status: completed
  - id: hooks-runner
    content: Create ScenarioHooks (Allure attachments) and CucumberRunnerTest (JUnit Platform entry point)
    status: completed
  - id: allure-config
    content: Create allure.properties and verify allure-maven plugin configuration
    status: completed
  - id: makefile-update
    content: Add test-e2e-openai, test-e2e-local, allure-report targets to root Makefile
    status: completed
isProject: false
---

# Java + Spring AI + Cucumber Acceptance Test Framework

## Context

The existing `llm-agent-service` (Python/FastAPI) exposes 4 REST endpoints per [openapi.json](llm-agent-service/openapi.json):
- `POST /api/v1/chat` -- send message, get AI response (with tool-calling/weather)
- `POST /api/v1/clear` -- clear conversation history
- `GET /api/v1/health` -- health check + LLM reachability
- `GET /api/v1/models` -- list available models

Lemonade Server is **OpenAI API compatible** at `POST /api/v1/chat/completions`, so Spring AI's OpenAI auto-configuration can target both OpenAI cloud and Lemonade by switching `spring.ai.openai.base-url`.

## Architecture

```mermaid
flowchart TB
    subgraph testFramework ["e2e-tests (Java/Maven)"]
        Features["Cucumber .feature files"]
        Steps["Step Definitions"]
        ApiClient["LlmAgentApiClient (RestClient)"]
        Evaluators["Spring AI Evaluators"]
        AllureReport["Allure Report"]
    end

    subgraph profiles ["Spring Profiles"]
        OpenAI["profile: openai"]
        Local["profile: local-llm"]
    end

    subgraph SUT ["System Under Test"]
        Agent["llm-agent-service :8001"]
    end

    subgraph LLMProviders ["LLM Providers"]
        OpenAICloud["OpenAI API"]
        Lemonade["Lemonade Server (local)"]
    end

    Features --> Steps
    Steps --> ApiClient
    Steps --> Evaluators
    ApiClient -->|"HTTP REST"| Agent
    Evaluators -->|"Spring AI ChatClient"| OpenAICloud
    Evaluators -->|"Spring AI ChatClient"| Lemonade
    OpenAI -.->|"base-url: api.openai.com"| OpenAICloud
    Local -.->|"base-url: localhost:8080"| Lemonade
    Steps --> AllureReport
```

## Project Structure

```
e2e-tests/
  pom.xml
  src/
    test/
      java/
        com/demo/e2e/
          config/
            TestConfig.java               -- Spring Boot test config + beans
            LlmAgentProperties.java       -- @ConfigurationProperties for SUT URL
          client/
            LlmAgentApiClient.java        -- REST client wrapping all 4 API endpoints
            dto/
              ChatRequest.java
              ChatResponse.java
              ClearRequest.java
              ClearResponse.java
              HealthResponse.java
              ModelsResponse.java
              UsageInfo.java
              ErrorResponse.java
          steps/
            HealthSteps.java              -- health/models step definitions
            ChatSteps.java                -- chat conversation step definitions
            ClearSteps.java               -- clear history step definitions
            EvaluationSteps.java          -- LLM quality evaluation steps
          hooks/
            ScenarioHooks.java            -- @Before/@After, Allure attachments
          runner/
            CucumberRunnerTest.java       -- JUnit Platform entry point
      resources/
        features/
          health.feature                  -- BDD scenarios for health/models
          chat.feature                    -- BDD scenarios for chat flow
          chat_weather.feature            -- BDD scenarios for weather tool-calling
          llm_quality.feature             -- LLM evaluation scenarios
        application.yml                   -- shared config
        application-openai.yml            -- OpenAI profile
        application-local-llm.yml         -- Lemonade profile
        allure.properties                 -- allure results directory
```

## Key Design Decisions

### 1. Maven Dependencies (pom.xml)

- **Spring Boot 3.4.x** parent POM
- **Spring AI 1.0.x** (`spring-ai-openai-spring-boot-starter`) -- provides `ChatClient`, `RelevancyEvaluator`, `FactCheckingEvaluator`
- **Cucumber 7.x** (`cucumber-java`, `cucumber-spring`, `cucumber-junit-platform-engine`)
- **Allure 2.x** (`allure-cucumber7-jvm`, `allure-junit-platform`) + `allure-maven` plugin
- **RestClient** (Spring 6 built-in) or `spring-boot-starter-web` for HTTP calls
- **Lombok** for DTOs (optional, can use records)
- **JUnit 5 Platform** as test engine

### 2. Dual LLM Profile Configuration

**application-openai.yml** (for OpenAI cloud -- used by Spring AI evaluators):
```yaml
spring:
  ai:
    openai:
      base-url: https://api.openai.com
      api-key: ${OPENAI_API_KEY}
      chat:
        options:
          model: gpt-4o-mini
          temperature: 0.0

llm-agent:
  base-url: http://localhost:8001
```

**application-local-llm.yml** (for Lemonade local LLM):
```yaml
spring:
  ai:
    openai:
      base-url: http://localhost:8080/api/v1
      api-key: lm-studio
      chat:
        completions-path: /chat/completions
        options:
          model: ${LOCAL_LLM_MODEL:llama-3.2-3b}
          temperature: 0.0

llm-agent:
  base-url: http://localhost:8001
```

Both profiles reuse Spring AI's OpenAI starter since Lemonade is OpenAI-compatible. The `api-key` for Lemonade can be any non-empty string.

### 3. REST API Client

`LlmAgentApiClient` wraps calls to the Python service using Spring's `RestClient`:

```java
@Component
public class LlmAgentApiClient {

    private final RestClient restClient;

    public LlmAgentApiClient(
            @Value("${llm-agent.base-url}") String baseUrl) {
        this.restClient = RestClient.builder()
                .baseUrl(baseUrl)
                .build();
    }

    public ChatResponse chat(String chatId, String message) { ... }
    public ClearResponse clear(String chatId) { ... }
    public HealthResponse health() { ... }
    public ModelsResponse models() { ... }
}
```

### 4. Cucumber Feature Files (BDD)

**health.feature** -- functional acceptance:
```gherkin
Feature: Service Health and Model Discovery

  Scenario: Health endpoint returns OK when LLM is reachable
    When I check the service health
    Then the status should be "ok"
    And the LLM should be reachable

  Scenario: List available models
    When I request the list of models
    Then the response should contain at least 1 model
```

**chat.feature** -- conversation acceptance:
```gherkin
Feature: Chat Conversations

  Background:
    Given the conversation history is cleared for chat "test-java-e2e"

  Scenario: Simple greeting
    When I send message "Hello!" to chat "test-java-e2e"
    Then I should receive a non-empty response
    And the response model should not be empty

  Scenario: Conversation maintains context
    When I send message "My name is Alice" to chat "test-java-e2e"
    And I send message "What is my name?" to chat "test-java-e2e"
    Then the response should contain "Alice"
```

**chat_weather.feature** -- tool-calling acceptance:
```gherkin
Feature: Weather Tool Integration

  Background:
    Given the conversation history is cleared for chat "weather-e2e"

  Scenario: Weather recommendation for a city
    When I send message "What should I wear in Kyiv today?" to chat "weather-e2e"
    Then the response should mention weather-related clothing
    And the response should reference "Kyiv"
```

**llm_quality.feature** -- LLM evaluation with Spring AI evaluators:
```gherkin
Feature: LLM Response Quality Evaluation

  Scenario: Response relevancy for weather query
    Given the conversation history is cleared for chat "eval-e2e"
    When I send message "What is the weather in London?" to chat "eval-e2e"
    Then the response should pass relevancy evaluation

  Scenario: Factual consistency of response
    Given the conversation history is cleared for chat "eval-fact"
    When I send message "What should I wear in Paris today?" to chat "eval-fact"
    Then the response should pass fact-checking evaluation
```

### 5. Spring AI Evaluators in Step Definitions

`EvaluationSteps.java` uses Spring AI's `RelevancyEvaluator` and `FactCheckingEvaluator`:

```java
@Then("the response should pass relevancy evaluation")
public void responsePassesRelevancy() {
    RelevancyEvaluator evaluator = new RelevancyEvaluator(chatClientBuilder);
    EvaluationRequest request = new EvaluationRequest(
        scenarioContext.getLastUserMessage(),
        List.of(new Content(scenarioContext.getLastResponse())),
        scenarioContext.getLastResponse()
    );
    EvaluationResponse result = evaluator.evaluate(request);
    assertThat(result.isPass())
        .as("Relevancy: " + result.getScore())
        .isTrue();
}
```

### 6. Allure Reporting Integration

- `allure-cucumber7-jvm` auto-captures Gherkin steps, scenarios, features
- `ScenarioHooks.java` attaches API request/response JSON as Allure attachments
- `allure-maven` plugin generates the HTML report via `mvn allure:serve`
- Feature files become readable test documentation in Allure with tags like `@smoke`, `@weather`, `@evaluation`

### 7. Scenario Context (shared state between steps)

A Spring-scoped bean holds state across steps within a scenario:

```java
@Component
@ScenarioScope
public class ScenarioContext {
    private String lastUserMessage;
    private ChatResponse lastChatResponse;
    // getters/setters
}
```

### 8. Running Tests

```bash
# Run with OpenAI
mvn clean test -Dspring.profiles.active=openai -DOPENAI_API_KEY=sk-...

# Run with local Lemonade LLM
mvn clean test -Dspring.profiles.active=local-llm -DLOCAL_LLM_MODEL=llama-3.2-3b

# Generate Allure report
mvn allure:serve

# Run specific tags only
mvn clean test -Dspring.profiles.active=openai -Dcucumber.filter.tags="@smoke"
```

### 9. Makefile Integration

Add targets to the root [Makefile](Makefile):

```makefile
test-e2e-openai:
	cd e2e-tests && mvn clean test -Dspring.profiles.active=openai

test-e2e-local:
	cd e2e-tests && mvn clean test -Dspring.profiles.active=local-llm

allure-report:
	cd e2e-tests && mvn allure:serve
```

## Files to Create

Total: ~20 files in the `e2e-tests/` directory:
- 1 `pom.xml`
- 8 Java source files (config, client, DTOs as records, steps, hooks, runner)
- 4 `.feature` files
- 3 `application*.yml` files
- 1 `allure.properties`
- Makefile updates (3 new targets)

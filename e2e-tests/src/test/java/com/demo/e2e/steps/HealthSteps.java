package com.demo.e2e.steps;

import com.demo.e2e.client.LlmAgentApiClient;
import com.demo.e2e.config.ScenarioContext;
import io.cucumber.java.en.Then;
import io.cucumber.java.en.When;

import static org.assertj.core.api.Assertions.assertThat;

public class HealthSteps {

    private final LlmAgentApiClient apiClient;
    private final ScenarioContext context;

    public HealthSteps(LlmAgentApiClient apiClient, ScenarioContext context) {
        this.apiClient = apiClient;
        this.context = context;
    }

    @When("I check the service health")
    public void checkServiceHealth() {
        context.setLastHealthResponse(apiClient.health());
    }

    @When("I request the list of models")
    public void requestModels() {
        context.setLastModelsResponse(apiClient.models());
    }

    @Then("the status should be {string}")
    public void statusShouldBe(String expectedStatus) {
        assertThat(context.getLastHealthResponse().status())
                .as("Service health status")
                .isEqualTo(expectedStatus);
    }

    @Then("the LLM should be reachable")
    public void llmShouldBeReachable() {
        assertThat(context.getLastHealthResponse().llmReachable())
                .as("LLM reachability")
                .isTrue();
    }

    @Then("the health status should not be empty")
    public void healthStatusNotEmpty() {
        assertThat(context.getLastHealthResponse().status())
                .as("Health status field")
                .isNotBlank();
    }

    @Then("the response should contain at least {int} model")
    public void responseShouldContainModels(int minCount) {
        assertThat(context.getLastModelsResponse().models())
                .as("Available models list")
                .hasSizeGreaterThanOrEqualTo(minCount);
    }
}

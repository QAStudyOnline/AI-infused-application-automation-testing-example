package com.demo.e2e.steps;

import com.demo.e2e.client.LlmAgentApiClient;
import com.demo.e2e.client.dto.ChatResponse;
import com.demo.e2e.config.ScenarioContext;
import io.cucumber.java.en.Given;
import io.cucumber.java.en.Then;
import io.cucumber.java.en.When;

import static org.assertj.core.api.Assertions.assertThat;

public class ChatSteps {

    private final LlmAgentApiClient apiClient;
    private final ScenarioContext context;

    public ChatSteps(LlmAgentApiClient apiClient, ScenarioContext context) {
        this.apiClient = apiClient;
        this.context = context;
    }

    @Given("the conversation history is cleared for chat {string}")
    public void clearConversationHistory(String chatId) {
        apiClient.clear(chatId);
    }

    @When("I send message {string} to chat {string}")
    public void sendMessage(String message, String chatId) {
        context.setLastUserMessage(message);
        ChatResponse response = apiClient.chat(chatId, message);
        context.setLastChatResponse(response);
    }

    @Then("I should receive a non-empty response")
    public void shouldReceiveNonEmptyResponse() {
        assertThat(context.getLastResponseText())
                .as("AI response text")
                .isNotBlank();
    }

    @Then("the response model should not be empty")
    public void responseModelNotEmpty() {
        assertThat(context.getLastChatResponse().model())
                .as("Response model name")
                .isNotBlank();
    }

    @Then("the response should contain {string}")
    public void responseShouldContain(String expected) {
        assertThat(context.getLastResponseText())
                .as("Response should contain '%s'", expected)
                .containsIgnoringCase(expected);
    }

    @Then("the response should not contain {string}")
    public void responseShouldNotContain(String unexpected) {
        assertThat(context.getLastResponseText())
                .as("Response should NOT contain '%s'", unexpected)
                .doesNotContainIgnoringCase(unexpected);
    }

    @Then("the response should mention weather-related clothing")
    public void responseShouldMentionClothing() {
        String response = context.getLastResponseText().toLowerCase();
        assertThat(response)
                .as("Response should mention clothing or weather-related terms")
                .satisfiesAnyOf(
                        r -> assertThat(r).contains("wear"),
                        r -> assertThat(r).contains("jacket"),
                        r -> assertThat(r).contains("coat"),
                        r -> assertThat(r).contains("clothing"),
                        r -> assertThat(r).contains("dress"),
                        r -> assertThat(r).contains("layer"),
                        r -> assertThat(r).contains("umbrella"),
                        r -> assertThat(r).contains("warm"),
                        r -> assertThat(r).contains("light"),
                        r -> assertThat(r).contains("sweater"),
                        r -> assertThat(r).contains("shirt")
                );
    }

    @Then("the response should reference {string}")
    public void responseShouldReference(String reference) {
        assertThat(context.getLastResponseText())
                .as("Response should reference '%s'", reference)
                .containsIgnoringCase(reference);
    }
}

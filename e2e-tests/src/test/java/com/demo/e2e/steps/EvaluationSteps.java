package com.demo.e2e.steps;

import com.demo.e2e.config.ScenarioContext;
import io.cucumber.java.en.Then;
import io.qameta.allure.Allure;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.evaluation.FactCheckingEvaluator;
import org.springframework.ai.chat.evaluation.RelevancyEvaluator;
import org.springframework.ai.document.Document;
import org.springframework.ai.evaluation.EvaluationRequest;
import org.springframework.ai.evaluation.EvaluationResponse;

import java.util.Collections;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

public class EvaluationSteps {

    private final ScenarioContext context;
    private final ChatClient.Builder chatClientBuilder;

    public EvaluationSteps(ScenarioContext context, ChatClient.Builder chatClientBuilder) {
        this.context = context;
        this.chatClientBuilder = chatClientBuilder;
    }

    @Then("the response should pass relevancy evaluation")
    public void responseShouldPassRelevancyEvaluation() {
        String userMessage = context.getLastUserMessage();
        String responseText = context.getLastResponseText();

        Allure.step("Evaluating relevancy with Spring AI RelevancyEvaluator");
        Allure.addAttachment("User Query", userMessage);
        Allure.addAttachment("AI Response", responseText);

        RelevancyEvaluator evaluator = new RelevancyEvaluator(chatClientBuilder);

        EvaluationRequest request = new EvaluationRequest(
                userMessage,
                List.of(new Document(responseText)),
                responseText
        );

        EvaluationResponse result = evaluator.evaluate(request);

        Allure.addAttachment("Evaluation Result",
                "Pass: " + result.isPass() + "\nScore: " + result.getScore());

        assertThat(result.isPass())
                .as("Relevancy evaluation - score: %s", result.getScore())
                .isTrue();
    }

    @Then("the response should pass fact-checking evaluation")
    public void responseShouldPassFactCheckingEvaluation() {
        String userMessage = context.getLastUserMessage();
        String responseText = context.getLastResponseText();

        Allure.step("Evaluating factual consistency with Spring AI FactCheckingEvaluator");
        Allure.addAttachment("Context (User Query)", userMessage);
        Allure.addAttachment("Claim (AI Response)", responseText);

        FactCheckingEvaluator evaluator = new FactCheckingEvaluator(chatClientBuilder);

        EvaluationRequest request = new EvaluationRequest(
                responseText,
                Collections.emptyList(),
                responseText
        );

        EvaluationResponse result = evaluator.evaluate(request);

        Allure.addAttachment("Fact-Check Result",
                "Pass: " + result.isPass() + "\nScore: " + result.getScore());

        assertThat(result.isPass())
                .as("Fact-checking evaluation - score: %s", result.getScore())
                .isTrue();
    }
}

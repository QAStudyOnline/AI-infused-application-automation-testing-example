package com.demo.e2e.hooks;

import com.demo.e2e.config.ScenarioContext;
import io.cucumber.java.After;
import io.cucumber.java.Before;
import io.cucumber.java.Scenario;
import io.qameta.allure.Allure;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;

public class ScenarioHooks {

    private static final Logger log = LoggerFactory.getLogger(ScenarioHooks.class);

    private final ScenarioContext context;

    @Value("${spring.profiles.active:default}")
    private String activeProfile;

    @Value("${llm-agent.base-url}")
    private String sutBaseUrl;

    public ScenarioHooks(ScenarioContext context) {
        this.context = context;
    }

    @Before
    public void beforeScenario(Scenario scenario) {
        log.info("Starting scenario: {} [profile={}]", scenario.getName(), activeProfile);

        Allure.label("profile", activeProfile);
        Allure.parameter("LLM Agent URL", sutBaseUrl);
        Allure.parameter("Active Profile", activeProfile);
    }

    @After
    public void afterScenario(Scenario scenario) {
        if (scenario.isFailed()) {
            attachDebugInfo();
        }

        log.info("Finished scenario: {} - {}", scenario.getName(), scenario.getStatus());
    }

    private void attachDebugInfo() {
        if (context.getLastChatResponse() != null) {
            Allure.addAttachment("Last Chat Response (on failure)",
                    "application/json",
                    context.getLastChatResponse().toString());
        }
        if (context.getLastUserMessage() != null) {
            Allure.addAttachment("Last User Message (on failure)",
                    "text/plain",
                    context.getLastUserMessage());
        }
    }
}

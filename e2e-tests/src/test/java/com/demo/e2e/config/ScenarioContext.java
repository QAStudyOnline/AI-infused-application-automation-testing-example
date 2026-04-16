package com.demo.e2e.config;

import com.demo.e2e.client.dto.ChatResponse;
import com.demo.e2e.client.dto.HealthResponse;
import com.demo.e2e.client.dto.ModelsResponse;
import io.cucumber.spring.ScenarioScope;
import org.springframework.stereotype.Component;

@Component
@ScenarioScope
public class ScenarioContext {

    private String lastUserMessage;
    private ChatResponse lastChatResponse;
    private HealthResponse lastHealthResponse;
    private ModelsResponse lastModelsResponse;

    public String getLastUserMessage() {
        return lastUserMessage;
    }

    public void setLastUserMessage(String lastUserMessage) {
        this.lastUserMessage = lastUserMessage;
    }

    public ChatResponse getLastChatResponse() {
        return lastChatResponse;
    }

    public void setLastChatResponse(ChatResponse lastChatResponse) {
        this.lastChatResponse = lastChatResponse;
    }

    public HealthResponse getLastHealthResponse() {
        return lastHealthResponse;
    }

    public void setLastHealthResponse(HealthResponse lastHealthResponse) {
        this.lastHealthResponse = lastHealthResponse;
    }

    public ModelsResponse getLastModelsResponse() {
        return lastModelsResponse;
    }

    public void setLastModelsResponse(ModelsResponse lastModelsResponse) {
        this.lastModelsResponse = lastModelsResponse;
    }

    public String getLastResponseText() {
        return lastChatResponse != null ? lastChatResponse.response() : null;
    }
}

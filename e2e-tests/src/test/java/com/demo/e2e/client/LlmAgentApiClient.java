package com.demo.e2e.client;

import com.demo.e2e.client.dto.*;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.qameta.allure.Allure;
import io.qameta.allure.Step;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.http.converter.json.MappingJackson2HttpMessageConverter;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
public class LlmAgentApiClient {

    private static final String CHAT_PATH = "/api/v1/chat";
    private static final String CLEAR_PATH = "/api/v1/clear";
    private static final String HEALTH_PATH = "/api/v1/health";
    private static final String MODELS_PATH = "/api/v1/models";

    private final RestClient restClient;

    public LlmAgentApiClient(RestClient.Builder builder,
                             ObjectMapper objectMapper,
                             @Value("${llm-agent.base-url}") String baseUrl) {
        this.restClient = builder
                .baseUrl(baseUrl)
                .requestFactory(new SimpleClientHttpRequestFactory())
                .messageConverters(converters -> {
                    converters.removeIf(c -> c instanceof MappingJackson2HttpMessageConverter);
                    converters.add(new MappingJackson2HttpMessageConverter(objectMapper));
                })
                .build();
    }

    @Step("Send chat message: \"{message}\" to chat \"{chatId}\"")
    public ChatResponse chat(String chatId, String message) {
        return chat(chatId, message, null);
    }

    @Step("Send chat message: \"{message}\" to chat \"{chatId}\" with system prompt")
    public ChatResponse chat(String chatId, String message, String systemPrompt) {
        var request = new ChatRequest(chatId, message, systemPrompt);
        attachJson("Chat Request", request);

        ChatResponse response = restClient.post()
                .uri(CHAT_PATH)
                .contentType(MediaType.APPLICATION_JSON)
                .body(request)
                .retrieve()
                .body(ChatResponse.class);

        attachJson("Chat Response", response);
        return response;
    }

    @Step("Clear conversation history for chat \"{chatId}\"")
    public ClearResponse clear(String chatId) {
        var request = new ClearRequest(chatId);

        ClearResponse response = restClient.post()
                .uri(CLEAR_PATH)
                .contentType(MediaType.APPLICATION_JSON)
                .body(request)
                .retrieve()
                .body(ClearResponse.class);

        attachJson("Clear Response", response);
        return response;
    }

    @Step("Check service health")
    public HealthResponse health() {
        HealthResponse response = restClient.get()
                .uri(HEALTH_PATH)
                .retrieve()
                .body(HealthResponse.class);

        attachJson("Health Response", response);
        return response;
    }

    @Step("List available models")
    public ModelsResponse models() {
        ModelsResponse response = restClient.get()
                .uri(MODELS_PATH)
                .retrieve()
                .body(ModelsResponse.class);

        attachJson("Models Response", response);
        return response;
    }

    private void attachJson(String name, Object obj) {
        Allure.addAttachment(name, "application/json", String.valueOf(obj));
    }
}

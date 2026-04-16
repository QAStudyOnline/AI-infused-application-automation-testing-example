package com.demo.e2e.client.dto;

import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

@JsonInclude(JsonInclude.Include.NON_NULL)
public class ChatRequest {

    @JsonProperty("chat_id")
    private final String chatId;

    @JsonProperty("message")
    private final String message;

    @JsonProperty("system_prompt")
    private final String systemPrompt;

    public ChatRequest(String chatId, String message) {
        this(chatId, message, null);
    }

    public ChatRequest(String chatId, String message, String systemPrompt) {
        this.chatId = chatId;
        this.message = message;
        this.systemPrompt = systemPrompt;
    }

    @JsonProperty("chat_id")
    public String getChatId() {
        return chatId;
    }

    @JsonProperty("message")
    public String getMessage() {
        return message;
    }

    @JsonProperty("system_prompt")
    public String getSystemPrompt() {
        return systemPrompt;
    }
}

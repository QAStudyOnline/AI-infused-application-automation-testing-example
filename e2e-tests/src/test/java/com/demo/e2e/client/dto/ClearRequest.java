package com.demo.e2e.client.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public class ClearRequest {

    @JsonProperty("chat_id")
    private final String chatId;

    public ClearRequest(String chatId) {
        this.chatId = chatId;
    }

    @JsonProperty("chat_id")
    public String getChatId() {
        return chatId;
    }
}

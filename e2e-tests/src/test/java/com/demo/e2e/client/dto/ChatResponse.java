package com.demo.e2e.client.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record ChatResponse(
        @JsonProperty("chat_id") String chatId,
        @JsonProperty("response") String response,
        @JsonProperty("model") String model,
        @JsonProperty("usage") UsageInfo usage
) {
}

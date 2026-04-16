package com.demo.e2e.client.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record ClearResponse(
        @JsonProperty("chat_id") String chatId,
        @JsonProperty("cleared") boolean cleared
) {
}

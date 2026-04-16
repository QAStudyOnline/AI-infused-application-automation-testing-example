package com.demo.e2e.client.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record HealthResponse(
        @JsonProperty("status") String status,
        @JsonProperty("llm_reachable") boolean llmReachable
) {
}
